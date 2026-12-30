import logging
import uuid

import allure
import pytest
from selenium import webdriver

from pages.admin import AdminLoginPage

ADMIN_EMAIL = 'admin@example.com'
ADMIN_PASSWORD = 'Admin123!'

logger = logging.getLogger('conftest')


def pytest_addoption(parser):
    parser.addoption('--browser', default='chrome', help='chrome / firefox / edge')
    parser.addoption('--base_url', default='http://localhost:8081', help='Базовый URL PrestaShop')


def pytest_configure(config):
    # selenium и urllib3 пишут каждую HTTP-команду в DEBUG и засоряют лог
    for name in ('selenium', 'urllib3'):
        logging.getLogger(name).setLevel(logging.WARNING)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """При падении теста (или его фикстур) прикладывает к allure-отчёту скриншот, URL и HTML страницы."""
    outcome = yield
    report = outcome.get_result()
    driver = getattr(item, 'driver', None)
    if report.failed and report.when in ('setup', 'call') and driver:
        logger.error('Тест %s упал на этапе %s, снимаю скриншот', item.nodeid, report.when)
        try:
            allure.attach(driver.get_screenshot_as_png(), 'screenshot', allure.attachment_type.PNG)
            allure.attach(driver.current_url, 'url', allure.attachment_type.URI_LIST)
            allure.attach(driver.page_source, 'page_source', allure.attachment_type.HTML)
        except Exception as error:  # браузер мог уже упасть — отчёт не должен ломаться
            logger.warning('Не удалось приложить артефакты: %s', error)


@pytest.fixture
def base_url(request):
    return request.config.getoption('--base_url').rstrip('/')


@pytest.fixture
def driver(request):
    browsers = {'chrome': webdriver.Chrome, 'firefox': webdriver.Firefox, 'edge': webdriver.Edge}
    browser = request.config.getoption('--browser')
    if browser not in browsers:
        raise ValueError(f'Неизвестный браузер: {browser}')
    logger.info('Запускаю браузер %s для теста %s', browser, request.node.name)
    driver = browsers[browser]()
    driver.maximize_window()
    request.node.driver = driver  # нужен хуку pytest_runtest_makereport для скриншота
    yield driver
    logger.info('Закрываю браузер %s', browser)
    driver.quit()


@pytest.fixture
def unique():
    return uuid.uuid4().hex[:8]


@pytest.fixture
def admin_dashboard(driver, base_url):
    return AdminLoginPage(driver, base_url).open().login(ADMIN_EMAIL, ADMIN_PASSWORD)


@pytest.fixture
def admin_products(admin_dashboard):
    return admin_dashboard.open_products()


@pytest.fixture
def product_name(admin_products, unique):
    """Создаёт товар через админку и удаляет его после теста, если он остался."""
    name = f'QA Product {unique}'
    admin_products.create_product(name)
    yield name
    logger.info('Очистка: удаляю товар "%s", если он остался', name)
    admin_products.open().search(name)
    if admin_products.has_product(name):
        admin_products.delete_product(name)
