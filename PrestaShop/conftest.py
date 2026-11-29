import pytest
from selenium import webdriver


def pytest_addoption(parser):
    parser.addoption('--browser', default='chrome', help='chrome / firefox / edge')
    parser.addoption('--base_url', default='http://localhost:8081', help='Базовый URL PrestaShop')


@pytest.fixture
def base_url(request):
    return request.config.getoption('--base_url').rstrip('/')


@pytest.fixture
def driver(request):
    browser = request.config.getoption('--browser')
    if browser == 'chrome':
        driver = webdriver.Chrome()
    elif browser == 'firefox':
        driver = webdriver.Firefox()
    elif browser == 'edge':
        driver = webdriver.Edge()
    else:
        raise ValueError(f'Неизвестный браузер: {browser}')

    driver.maximize_window()
    yield driver
    driver.quit()
