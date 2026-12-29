import pytest

from pages.admin import AdminLoginPage
from pages.shop import CatalogPage, HomePage, ProductPage, RegistrationPage


@pytest.mark.parametrize('page', [HomePage, CatalogPage, ProductPage, AdminLoginPage, RegistrationPage])
def test_page_elements(driver, base_url, page):
    page(driver, base_url).open().check_elements()
