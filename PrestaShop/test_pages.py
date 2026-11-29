from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def check_elements(driver, selectors):
    """Явное ожидание (WebDriverWait + EC): ждём, пока каждый элемент станет видимым."""
    wait = WebDriverWait(driver, 10)
    for selector in selectors:
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))


def test_home_page(driver, base_url):
    driver.get(base_url)
    check_elements(driver, [
        '#_desktop_logo img',
        "#search_widget input[name='s']",
        '#_desktop_currency_selector',
        '#_desktop_cart .blockcart',
        '.product-miniature',
        '#footer',
    ])


def test_catalog_page(driver, base_url):
    driver.get(f'{base_url}/3-clothes')
    check_elements(driver, [
        '#category h1',
        '#js-product-list',
        '.product-miniature',
        '#js-product-list-top .products-sort-order',
        '#search_filters_wrapper',
    ])


def test_product_page(driver, base_url):
    driver.get(f'{base_url}/art/3-13-the-best-is-yet-to-come-framed-poster.html')
    check_elements(driver, [
        'h1',
        '.product-cover img',
        '.current-price',
        '#quantity_wanted',
        'button.add-to-cart',
    ])


def test_admin_login_page(driver, base_url):
    # Неявное ожидание: find_element сам ждёт появления элемента до 5 секунд
    driver.implicitly_wait(5)
    driver.get(f'{base_url}/administration/')
    for selector in [
        '#login_form',
        "#login_form input[name='email']",
        "#login_form input[name='passwd']",
        "#login_form button[name='submitLogin']",
        'a#forgot-password-link',
    ]:
        assert driver.find_element(By.CSS_SELECTOR, selector).is_displayed(), selector


def test_registration_page(driver, base_url):
    driver.get(f'{base_url}/registration')
    check_elements(driver, [
        '#customer-form',
        '#field-firstname',
        '#field-lastname',
        '#field-email',
        '#field-password',
        "#customer-form button[type='submit']",
    ])
