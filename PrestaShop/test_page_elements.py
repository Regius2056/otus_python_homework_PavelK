import allure
import pytest

from pages.admin import AdminLoginPage
from pages.shop import CatalogPage, HomePage, ProductPage, RegistrationPage


@allure.epic('PrestaShop')
@allure.feature('Элементы страниц')
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(
    'page',
    [HomePage, CatalogPage, ProductPage, AdminLoginPage, RegistrationPage],
    ids=lambda page: page.__name__,
)
def test_page_elements(driver, base_url, page):
    allure.dynamic.title(f'Наличие обязательных элементов: {page.__name__}')
    page(driver, base_url).open().check_elements()
