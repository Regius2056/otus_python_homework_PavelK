import random

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class ShopPage(BasePage):
    """Общая для всех страниц витрины шапка: валюта и меню пользователя."""

    CURRENCY = (By.CSS_SELECTOR, "#_desktop_currency_selector button[data-toggle='dropdown']")
    OTHER_CURRENCY = (By.CSS_SELECTOR, '#_desktop_currency_selector .dropdown-menu li:not(.current) a')
    ACCOUNT_NAME = (By.CSS_SELECTOR, '#_desktop_user_info a.account span')
    PRICES = (By.CSS_SELECTOR, '.product-miniature .product-price-and-shipping .price')

    def currency(self):
        return self.find(self.CURRENCY).text

    def switch_currency(self):
        self.click(self.CURRENCY)
        self.click(self.OTHER_CURRENCY)

    def prices(self):
        return [el.text for el in self.find_all(self.PRICES)]

    def wait_prices_changed(self, old_prices):
        def changed(driver):
            prices = [el.text for el in driver.find_elements(*self.PRICES)]
            return prices if len(prices) == len(old_prices) and prices != old_prices else False

        return self.wait.until(changed)

    def account_name(self):
        return self.find(self.ACCOUNT_NAME).text


class HomePage(ShopPage):
    PRODUCT_TITLES = (By.CSS_SELECTOR, '.product-miniature .product-title a')
    elements = (
        (By.CSS_SELECTOR, '#_desktop_logo img'),
        (By.CSS_SELECTOR, "#search_widget input[name='s']"),
        (By.CSS_SELECTOR, '#_desktop_currency_selector'),
        (By.CSS_SELECTOR, '#_desktop_cart .blockcart'),
        (By.CSS_SELECTOR, '.product-miniature'),
        (By.CSS_SELECTOR, '#footer'),
    )

    def open_random_product(self):
        random.choice(self.find_all(self.PRODUCT_TITLES)).click()
        return ProductPage(self.driver, self.base_url)


class CatalogPage(ShopPage):
    path = '/3-clothes'
    elements = (
        (By.CSS_SELECTOR, '#category h1'),
        (By.CSS_SELECTOR, '#js-product-list'),
        (By.CSS_SELECTOR, '.product-miniature'),
        (By.CSS_SELECTOR, '#js-product-list-top .products-sort-order'),
        (By.CSS_SELECTOR, '#search_filters_wrapper'),
    )


class ProductPage(ShopPage):
    path = '/art/3-13-the-best-is-yet-to-come-framed-poster.html'
    TITLE = (By.CSS_SELECTOR, 'h1')
    ADD_TO_CART = (By.CSS_SELECTOR, 'button.add-to-cart')
    CART_MODAL = (By.ID, 'blockcart-modal')
    elements = (
        TITLE,
        (By.CSS_SELECTOR, '.product-cover img'),
        (By.CSS_SELECTOR, '.current-price'),
        (By.CSS_SELECTOR, '#quantity_wanted'),
        ADD_TO_CART,
    )

    def name(self):
        # берём из карточки: в плитках длинные названия обрезаются
        return self.find(self.TITLE).text

    def add_to_cart(self):
        self.click(self.ADD_TO_CART)
        self.find(self.CART_MODAL)


class CartPage(ShopPage):
    path = '/cart?action=show'
    ITEM = (By.CSS_SELECTOR, '.cart-item')

    def text(self):
        return self.find(self.ITEM).text


class RegistrationPage(ShopPage):
    path = '/registration'
    FIRST_NAME = (By.ID, 'field-firstname')
    LAST_NAME = (By.ID, 'field-lastname')
    EMAIL = (By.ID, 'field-email')
    PASSWORD = (By.ID, 'field-password')
    SUBMIT = (By.CSS_SELECTOR, "#customer-form button[type='submit']")
    # radio/чекбоксы спрятаны виджетами темы, но без них форма не отправится
    CHECKBOXES = (
        (By.ID, 'field-id_gender-1'),
        (By.NAME, 'psgdpr'),
        (By.NAME, 'customer_privacy'),
    )
    elements = ((By.ID, 'customer-form'), FIRST_NAME, LAST_NAME, EMAIL, PASSWORD, SUBMIT)

    def register(self, first_name, last_name, email, password):
        self.type(self.FIRST_NAME, first_name)
        self.type(self.LAST_NAME, last_name)
        self.type(self.EMAIL, email)
        self.type(self.PASSWORD, password)
        for locator in self.CHECKBOXES:
            checkbox = self.wait.until(EC.presence_of_element_located(locator))
            self.driver.execute_script('arguments[0].checked = true;', checkbox)
        self.click(self.SUBMIT)
        self.wait.until(lambda driver: '/registration' not in driver.current_url)
