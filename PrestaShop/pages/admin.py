import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class AdminLoginPage(BasePage):
    path = '/administration/'
    FORM = (By.ID, 'login_form')
    EMAIL = (By.CSS_SELECTOR, "#login_form input[name='email']")
    PASSWORD = (By.CSS_SELECTOR, "#login_form input[name='passwd']")
    SUBMIT = (By.CSS_SELECTOR, "#login_form button[name='submitLogin']")
    elements = (FORM, EMAIL, PASSWORD, SUBMIT, (By.CSS_SELECTOR, 'a#forgot-password-link'))

    def login(self, email, password):
        # шаг через with, а не декоратор: иначе пароль попадёт в параметры шага отчёта
        with allure.step(f'Войти в админку как {email}'):
            self.logger.info('Логинюсь в админку как %s', email)
            self.type(self.EMAIL, email)
            self.type(self.PASSWORD, password, secret=True)
            self.click(self.SUBMIT)
            self._wait(EC.url_contains('controller=AdminDashboard'), 'переход на дашборд админки')
        return AdminDashboardPage(self.driver, self.base_url)

    @allure.step('Проверить, что открыта форма логина')
    def check_login_form(self):
        self.logger.info('Проверяю форму логина')
        self.find(self.FORM)


class AdminDashboardPage(BasePage):
    EMPLOYEE = (By.ID, 'employee_infos')
    LOGOUT = (By.ID, 'header_logout')
    PRODUCTS = (By.CSS_SELECTOR, '#subtab-AdminProducts a')

    @allure.step('Проверить, что админ залогинен')
    def check_logged_in(self):
        self.logger.info('Проверяю блок сотрудника в шапке')
        self.find(self.EMPLOYEE)

    # ссылки админки содержат токен, поэтому берём их из меню, а не собираем вручную
    @allure.step('Выйти из админки')
    def logout(self):
        self.logger.info('Выхожу из админки')
        self.driver.get(self.href(self.LOGOUT))
        return AdminLoginPage(self.driver, self.base_url)

    @allure.step('Перейти в раздел товаров')
    def open_products(self):
        self.logger.info('Перехожу в раздел товаров')
        return AdminProductsPage(self.driver, self.base_url, self.href(self.PRODUCTS)).open()


class AdminProductsPage(BasePage):
    GRID = (By.ID, 'product_grid_table')
    FILTER_NAME = (By.ID, 'product_name')
    SEARCH = (By.CSS_SELECTOR, '.grid-search-button')
    NEW_PRODUCT = (By.ID, 'page-header-desc-configuration-add')
    CONFIRM_DELETE = (By.CSS_SELECTOR, '#product-grid-confirm-modal .btn-danger')

    def __init__(self, driver, base_url, url):
        super().__init__(driver, base_url)
        self.url = url

    @staticmethod
    def row(name):
        # привязка к гриду: в debug-режиме на странице есть и другие таблицы
        return By.XPATH, (
            "//table[@id='product_grid_table']//td[contains(@class, 'column-name')]"
            f"//a[normalize-space()='{name}']/ancestor::tr[1]"
        )

    @allure.step('Открыть список товаров')
    def open(self):
        self.logger.info('Открываю список товаров')
        self.driver.get(self.url)
        self.find(self.GRID)
        return self

    @allure.step('Создать товар {name}')
    def create_product(self, name):
        self.logger.info('Создаю товар "%s"', name)
        self.driver.get(self.href(self.NEW_PRODUCT))
        AdminProductFormPage(self.driver, self.base_url).create(name)

    @allure.step('Найти товар {name} через фильтр')
    def search(self, name):
        self.logger.info('Фильтрую товары по названию "%s"', name)
        grid = self.find(self.GRID)
        self.type(self.FILTER_NAME, name)
        self.click(self.SEARCH)
        self._wait(EC.staleness_of(grid), 'обновление грида товаров')
        self.find(self.GRID)

    @allure.step('Проверить наличие товара {name} в списке')
    def has_product(self, name):
        found = bool(self.driver.find_elements(*self.row(name)))
        self.logger.info('Товар "%s" %s в списке', name, 'найден' if found else 'не найден')
        return found

    @allure.step('Удалить товар {name}')
    def delete_product(self, name):
        self.logger.info('Удаляю товар "%s"', name)
        row = self.find(self.row(name))
        self.js_click(row.find_element(By.CSS_SELECTOR, '.dropdown-toggle-dots'))
        row.find_element(By.CSS_SELECTOR, '.grid-delete-row-link').click()
        self.click(self.CONFIRM_DELETE)
        self.wait_success('Successful deletion')


class AdminProductFormPage(BasePage):
    PRODUCT_TYPE = (By.ID, 'create_product_type')
    CREATE = (By.ID, 'create_product_create')
    NAME = (By.ID, 'product_header_name_1')
    SAVE = (By.ID, 'product_footer_save')

    @allure.step('Заполнить и сохранить форму товара {name}')
    def create(self, name):
        # PrestaShop 8.1: сначала выбор типа товара, потом сама форма
        self.logger.info('Выбираю тип товара "standard"')
        product_type = self._wait(EC.presence_of_element_located(self.PRODUCT_TYPE), 'выбор типа товара')
        Select(product_type).select_by_value('standard')
        self.click(self.CREATE)
        self.logger.info('Заполняю название "%s" и сохраняю', name)
        self.type(self.NAME, name)
        self.click(self.SAVE)
        self.wait_success('Successful update')
