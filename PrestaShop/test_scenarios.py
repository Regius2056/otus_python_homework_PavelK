import random

import pytest
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ADMIN_EMAIL = 'admin@example.com'
ADMIN_PASSWORD = 'Admin123!'
PRICE = (By.CSS_SELECTOR, '.product-miniature .product-price-and-shipping .price')


class PricesChanged:
    """Своё условие ожидания: цены на странице стали не такими, как были."""

    def __init__(self, old_prices):
        self.old_prices = old_prices

    def __call__(self, driver):
        prices = [el.text for el in driver.find_elements(*PRICE)]
        if len(prices) == len(self.old_prices) and prices != self.old_prices:
            return prices
        return False


def test_admin_login_logout(driver, base_url):
    wait = WebDriverWait(driver, 10)
    driver.get(f'{base_url}/administration/')

    email = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#login_form input[name='email']")))
    email.send_keys(ADMIN_EMAIL)
    driver.find_element(By.CSS_SELECTOR, "#login_form input[name='passwd']").send_keys(ADMIN_PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "#login_form button[name='submitLogin']").click()

    # логин выполнен: открылся дашборд и видно меню сотрудника
    wait.until(EC.url_contains('controller=AdminDashboard'))
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '#employee_infos')))

    # ссылка выхода спрятана в выпадающем меню, поэтому просто переходим по ней
    logout_url = driver.find_element(By.CSS_SELECTOR, '#header_logout').get_attribute('href')
    driver.get(logout_url)
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '#login_form')))


def test_add_random_product_to_cart(driver, base_url):
    wait = WebDriverWait(driver, 10)
    driver.get(base_url)

    products = wait.until(EC.visibility_of_all_elements_located((By.CSS_SELECTOR, '.product-miniature .product-title a')))
    random.choice(products).click()

    # название берём из карточки: в плитке на главной длинные названия обрезаются
    name = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'h1'))).text
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button.add-to-cart'))).click()
    wait.until(EC.visibility_of_element_located((By.ID, 'blockcart-modal')))

    driver.get(f'{base_url}/cart?action=show')
    cart = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '.cart-item')))
    assert name.lower() in cart.text.lower()


@pytest.mark.parametrize('path', ['', '/3-clothes'], ids=['home', 'catalog'])
def test_currency_change_changes_prices(driver, base_url, path):
    wait = WebDriverWait(driver, 10, ignored_exceptions=[StaleElementReferenceException])
    driver.get(base_url + path)

    old_prices = [el.text for el in wait.until(EC.visibility_of_all_elements_located(PRICE))]

    wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "#_desktop_currency_selector button[data-toggle='dropdown']"),
    )).click()
    wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, '#_desktop_currency_selector .dropdown-menu li:not(.current) a'),
    )).click()

    new_prices = wait.until(PricesChanged(old_prices))
    assert new_prices != old_prices
