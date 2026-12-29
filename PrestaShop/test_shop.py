import pytest

from pages.shop import CartPage, CatalogPage, HomePage, RegistrationPage


def test_add_random_product_to_cart(driver, base_url):
    product = HomePage(driver, base_url).open().open_random_product()
    name = product.name()
    product.add_to_cart()

    cart = CartPage(driver, base_url).open()
    assert name.lower() in cart.text().lower()


@pytest.mark.parametrize('page', [HomePage, CatalogPage], ids=['home', 'catalog'])
def test_switch_currency(driver, base_url, page):
    page = page(driver, base_url).open()
    old_currency, old_prices = page.currency(), page.prices()

    page.switch_currency()

    assert page.wait_prices_changed(old_prices) != old_prices
    assert page.currency() != old_currency


def test_register_new_user(driver, base_url, unique):
    page = RegistrationPage(driver, base_url).open()
    # фамилия только из букв: PrestaShop валидирует её как имя
    page.register('QA', 'Automation', f'qa_{unique}@example.com', 'Str0ng!Pass1')
    assert page.account_name() == 'QA Automation'
