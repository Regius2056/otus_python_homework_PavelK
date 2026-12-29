import uuid

import pytest
from selenium import webdriver

from pages.admin import AdminLoginPage

ADMIN_EMAIL = 'admin@example.com'
ADMIN_PASSWORD = 'Admin123!'


def pytest_addoption(parser):
    parser.addoption('--browser', default='chrome', help='chrome / firefox / edge')
    parser.addoption('--base_url', default='http://localhost:8081', help='Базовый URL PrestaShop')


@pytest.fixture
def base_url(request):
    return request.config.getoption('--base_url').rstrip('/')


@pytest.fixture
def driver(request):
    browsers = {'chrome': webdriver.Chrome, 'firefox': webdriver.Firefox, 'edge': webdriver.Edge}
    browser = request.config.getoption('--browser')
    if browser not in browsers:
        raise ValueError(f'Неизвестный браузер: {browser}')
    driver = browsers[browser]()
    driver.maximize_window()
    yield driver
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
    admin_products.open().search(name)
    if admin_products.has_product(name):
        admin_products.delete_product(name)
