import allure
import pytest

from pages.shop import CartPage, CatalogPage, HomePage, RegistrationPage


@allure.epic('PrestaShop')
@allure.feature('Витрина')
class TestShop:
    @allure.story('Корзина')
    @allure.title('Добавление случайного товара в корзину')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_random_product_to_cart(self, driver, base_url):
        product = HomePage(driver, base_url).open().open_random_product()
        name = product.name()
        product.add_to_cart()

        cart = CartPage(driver, base_url).open()
        with allure.step(f'Проверить, что товар "{name}" в корзине'):
            assert name.lower() in cart.text().lower()

    @allure.story('Валюта')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize('page', [HomePage, CatalogPage], ids=['home', 'catalog'])
    def test_switch_currency(self, driver, base_url, page):
        allure.dynamic.title(f'Смена валюты на странице {page.__name__}')
        page = page(driver, base_url).open()
        old_currency, old_prices = page.currency(), page.prices()

        page.switch_currency()

        with allure.step('Проверить, что изменились цены и валюта'):
            assert page.wait_prices_changed(old_prices) != old_prices
            assert page.currency() != old_currency

    @allure.story('Регистрация')
    @allure.title('Регистрация нового пользователя')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_register_new_user(self, driver, base_url, unique):
        page = RegistrationPage(driver, base_url).open()
        # фамилия только из букв: PrestaShop валидирует её как имя
        page.register('QA', 'Automation', f'qa_{unique}@example.com', 'Str0ng!Pass1')

        with allure.step('Проверить имя пользователя в шапке'):
            assert page.account_name() == 'QA Automation'
