import logging

import allure
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    path = ''
    elements = ()  # обязательные элементы страницы для check_elements()

    def __init__(self, driver, base_url, timeout=15):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout, ignored_exceptions=[StaleElementReferenceException])
        # у каждой страницы свой логгер: pages.HomePage, pages.AdminProductsPage и т.д.
        self.logger = logging.getLogger(f'pages.{type(self).__name__}')

    def _wait(self, condition, description):
        """Ожидание с логированием ошибки, если условие не выполнилось за таймаут."""
        try:
            return self.wait.until(condition)
        except TimeoutException:
            self.logger.error('Не дождались: %s (url: %s)', description, self.driver.current_url)
            raise

    def open(self):
        url = self.base_url + self.path
        with allure.step(f'Открыть страницу {url}'):
            self.logger.info('Открываю страницу %s', url)
            self.driver.get(url)
        return self

    def find(self, locator):
        self.logger.debug('Ищу видимый элемент %s', locator)
        return self._wait(EC.visibility_of_element_located(locator), f'видимость элемента {locator}')

    def find_all(self, locator):
        self.logger.debug('Ищу видимые элементы %s', locator)
        return self._wait(EC.visibility_of_all_elements_located(locator), f'видимость элементов {locator}')

    def click(self, locator):
        self.logger.debug('Кликаю по элементу %s', locator)
        self._wait(EC.element_to_be_clickable(locator), f'кликабельность элемента {locator}').click()

    def type(self, locator, text, secret=False):
        self.logger.debug('Ввожу "%s" в поле %s', '***' if secret else text, locator)
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def href(self, locator):
        """Ссылка элемента, который может быть скрыт (например, в выпадающем меню)."""
        href = self._wait(EC.presence_of_element_located(locator), f'наличие элемента {locator}').get_attribute('href')
        self.logger.debug('Ссылка элемента %s: %s', locator, href)
        return href

    def js_click(self, element):
        self.logger.debug('Кликаю через JS по элементу %s', element.tag_name)
        self.driver.execute_script('arguments[0].click();', element)

    def wait_success(self, text):
        self.logger.info('Жду сообщение об успехе "%s"', text)
        self.find((By.XPATH, f"//div[contains(@class, 'alert-success') and contains(., '{text}')]"))

    def check_elements(self):
        with allure.step(f'Проверить обязательные элементы страницы {type(self).__name__}'):
            self.logger.info('Проверяю %d обязательных элементов', len(self.elements))
            for locator in self.elements:
                self.find(locator)
