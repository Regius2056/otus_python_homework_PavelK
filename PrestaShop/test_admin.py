import allure


@allure.epic('PrestaShop')
@allure.feature('Админка')
class TestAdmin:
    @allure.story('Авторизация')
    @allure.title('Логин и логаут администратора')
    @allure.severity(allure.severity_level.BLOCKER)
    def test_admin_login_logout(self, admin_dashboard):
        admin_dashboard.check_logged_in()

        login_page = admin_dashboard.logout()
        login_page.check_login_form()

    @allure.story('Товары')
    @allure.title('Добавление нового товара')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_product(self, admin_products, product_name):
        admin_products.open().search(product_name)

        with allure.step(f'Проверить, что товар {product_name} есть в списке'):
            assert admin_products.has_product(product_name)

    @allure.story('Товары')
    @allure.title('Удаление товара')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_product(self, admin_products, product_name):
        admin_products.open().search(product_name)
        admin_products.delete_product(product_name)

        admin_products.open().search(product_name)
        with allure.step(f'Проверить, что товара {product_name} больше нет в списке'):
            assert not admin_products.has_product(product_name)
