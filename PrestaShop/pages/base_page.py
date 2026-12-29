from selenium.common.exceptions import StaleElementReferenceException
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

    def open(self):
        self.driver.get(self.base_url + self.path)
        return self

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def href(self, locator):
        """Ссылка элемента, который может быть скрыт (например, в выпадающем меню)."""
        return self.wait.until(EC.presence_of_element_located(locator)).get_attribute('href')

    def js_click(self, element):
        self.driver.execute_script('arguments[0].click();', element)

    def wait_success(self, text):
        self.find((By.XPATH, f"//div[contains(@class, 'alert-success') and contains(., '{text}')]"))

    def check_elements(self):
        for locator in self.elements:
            self.find(locator)
