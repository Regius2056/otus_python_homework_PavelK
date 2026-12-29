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
        self.type(self.EMAIL, email)
        self.type(self.PASSWORD, password)
        self.click(self.SUBMIT)
        self.wait.until(EC.url_contains('controller=AdminDashboard'))
        return AdminDashboardPage(self.driver, self.base_url)


class AdminDashboardPage(BasePage):
    EMPLOYEE = (By.ID, 'employee_infos')
    LOGOUT = (By.ID, 'header_logout')
    PRODUCTS = (By.CSS_SELECTOR, '#subtab-AdminProducts a')

    # ссылки админки содержат токен, поэтому берём их из меню, а не собираем вручную
    def logout(self):
        self.driver.get(self.href(self.LOGOUT))
        return AdminLoginPage(self.driver, self.base_url)

    def open_products(self):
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

    def open(self):
        self.driver.get(self.url)
        self.find(self.GRID)
        return self

    def create_product(self, name):
        self.driver.get(self.href(self.NEW_PRODUCT))
        AdminProductFormPage(self.driver, self.base_url).create(name)

    def search(self, name):
        grid = self.find(self.GRID)
        self.type(self.FILTER_NAME, name)
        self.click(self.SEARCH)
        self.wait.until(EC.staleness_of(grid))
        self.find(self.GRID)

    def has_product(self, name):
        return bool(self.driver.find_elements(*self.row(name)))

    def delete_product(self, name):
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

    def create(self, name):
        # PrestaShop 8.1: сначала выбор типа товара, потом сама форма
        Select(self.wait.until(EC.presence_of_element_located(self.PRODUCT_TYPE))).select_by_value('standard')
        self.click(self.CREATE)
        self.type(self.NAME, name)
        self.click(self.SAVE)
        self.wait_success('Successful update')
