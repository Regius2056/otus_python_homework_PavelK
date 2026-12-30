import random

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class ShopPage(BasePage):
    """Общая для всех страниц витрины шапка: валюта и меню пользователя."""

    CURRENCY = (By.CSS_SELECTOR, "#_desktop_currency_selector button[data-toggle='dropdown']")
    OTHER_CURRENCY = (By.CSS_SELECTOR, '#_desktop_currency_selector .dropdown-menu li:not(.current) a')
    ACCOUNT_NAME = (By.CSS_SELECTOR, '#_desktop_user_info a.account span')
    PRICES = (By.CSS_SELECTOR, '.product-miniature .product-price-and-shipping .price')

    @allure.step('Получить текущую валюту')
    def currency(self):
        currency = self.find(self.CURRENCY).text
        self.logger.info('Текущая валюта: %s', currency)
        return currency

    @allure.step('Переключить валюту')
    def switch_currency(self):
        self.logger.info('Переключаю валюту')
        self.click(self.CURRENCY)
        self.click(self.OTHER_CURRENCY)

    @allure.step('Получить цены товаров')
    def prices(self):
        prices = [el.text for el in self.find_all(self.PRICES)]
        self.logger.info('Цены товаров: %s', prices)
        return prices

    @allure.step('Дождаться изменения цен')
    def wait_prices_changed(self, old_prices):
        def changed(driver):
            prices = [el.text for el in driver.find_elements(*self.PRICES)]
            return prices if len(prices) == len(old_prices) and prices != old_prices else False

        new_prices = self._wait(changed, 'изменение цен после смены валюты')
        self.logger.info('Цены изменились: %s', new_prices)
        return new_prices

    @allure.step('Получить имя пользователя в шапке')
    def account_name(self):
        name = self.find(self.ACCOUNT_NAME).text
        self.logger.info('Имя пользователя в шапке: %s', name)
        return name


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

    @allure.step('Открыть случайный товар с главной')
    def open_random_product(self):
        product = random.choice(self.find_all(self.PRODUCT_TITLES))
        self.logger.info('Открываю случайный товар "%s"', product.text)
        product.click()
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

    @allure.step('Получить название товара')
    def name(self):
        # берём из карточки: в плитках длинные названия обрезаются
        name = self.find(self.TITLE).text
        self.logger.info('Название товара: %s', name)
        return name

    @allure.step('Добавить товар в корзину')
    def add_to_cart(self):
        self.logger.info('Добавляю товар в корзину')
        self.click(self.ADD_TO_CART)
        self.find(self.CART_MODAL)


class CartPage(ShopPage):
    path = '/cart?action=show'
    ITEM = (By.CSS_SELECTOR, '.cart-item')

    @allure.step('Получить текст позиции в корзине')
    def text(self):
        text = self.find(self.ITEM).text
        self.logger.info('Позиция в корзине: %s', text.replace('\n', ' | '))
        return text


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
        # шаг через with, а не декоратор: иначе пароль попадёт в параметры шага отчёта
        with allure.step(f'Зарегистрировать пользователя {email}'):
            self.logger.info('Регистрирую пользователя %s %s <%s>', first_name, last_name, email)
            self.type(self.FIRST_NAME, first_name)
            self.type(self.LAST_NAME, last_name)
            self.type(self.EMAIL, email)
            self.type(self.PASSWORD, password, secret=True)
            for locator in self.CHECKBOXES:
                checkbox = self._wait(EC.presence_of_element_located(locator), f'наличие чекбокса {locator}')
                self.driver.execute_script('arguments[0].checked = true;', checkbox)
            self.click(self.SUBMIT)
            self._wait(lambda driver: '/registration' not in driver.current_url, 'уход со страницы регистрации')
