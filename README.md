# otus_python_homework_PavelK

## PrestaShop: автотесты по паттерну PageObject

Тестируемое окружение (из `docker-compose.yaml`):

| Адрес | Что там |
| --- | --- |
| `http://localhost:8081/` | витрина PrestaShop 8.1.5 |
| `http://localhost:8081/administration/` | раздел администратора (`admin@example.com` / `Admin123!`) |
| `http://localhost:8888/` | phpMyAdmin (доступ к БД для ручных проверок, в тестах не используется) |

### Структура

```
PrestaShop/
├── conftest.py                     фикстуры: браузер, URL, логин админки, уникальные данные
├── pages/
│   ├── base_page.py                BasePage: переходы, явные ожидания, действия, состав страницы
│   ├── components/header.py        верхнее меню витрины: валюты, корзина, меню покупателя
│   ├── shop/                       HomePage, CatalogPage, ProductPage, CartPage, RegistrationPage
│   └── admin/                      AdminLoginPage, AdminDashboardPage,
│                                   AdminProductsPage, AdminProductFormPage
└── tests/
    ├── test_page_elements.py       состав страниц (перенос test_pages.py)
    ├── test_scenarios.py           логин/логаут админки, товар в корзине (перенос test_scenarios.py)
    ├── test_admin_products.py      добавление и удаление товара в администраторе
    ├── test_registration.py        регистрация нового покупателя
    └── test_currency.py            переключение валют из верхнего меню
```

В тестах нет ни одного селектора: тест описывает шаги сценария методами страниц, все локаторы живут в PageObject-классах. Общие для витрины элементы (шапка, валюта, меню покупателя) вынесены в компонент `Header`, который доступен любой странице витрины через `page.header`.

### Запуск

```bash
pytest PrestaShop                                        # chrome, с окном браузера
pytest PrestaShop --headless                             # без окна
pytest PrestaShop --browser=firefox --headless
pytest PrestaShop --base_url=http://localhost:8081
pytest PrestaShop --admin_email=admin@example.com --admin_password='Admin123!'
```

Итог прогона: **15 тестов, все проходят** (~1.5 минуты, 15 вызовов браузера).

### Особенности PrestaShop 8.1, учтённые в PageObject

1. **Токены в ссылках админки.** URL раздела с `?controller=AdminProducts` без токена отвечает «Invalid security token», а токен меняется от страницы к странице. Поэтому ссылка на список товаров берётся из меню (`#subtab-AdminProducts a`) и далее используется как есть — `AdminDashboardPage.open_products()`.
2. **Фильтры грида товаров помнятся сервером по сотруднику**, а не по сессии браузера: значения полей фильтра возвращаются даже в новом браузере. Обычный `element.clear()` грид не обновляет (он слушает события `input`/`change`), поэтому `AdminProductsPage.reset_filters()` обнуляет поля через JS с рассылкой событий и нажимает кнопку поиска.
3. **Грид перечитывается асинхронно.** Ожидание построено по атрибуту `data-query` таблицы: `wait_grid_ready(expected_in_query=...)` ждёт запрос именно с новым фильтром, иначе есть риск прочитать старые строки и получить ложнозелёный/ложнопадный тест.
4. **Symfony Debug Toolbar** (`PS_DEV_MODE=1`) добавляет на страницу свои таблицы, поэтому все локаторы списка привязаны к контейнеру `#product_grid_table`.
5. **В форме стандартного товара нет поля базовой цены** — в этой сборке 8.1 доступны только retail price, cost price и price per unit. Факт добавления товара проверяется по появлению в списке с ожидаемыми `id`, категорией и количеством; количество задаётся на вкладке Stocks, поля висящих во вкладках полей заполняются только после клика по вкладке.
6. **После регистрации покупателя редирект ведёт на главную**, а не в «Мой кабинет». Успех регистрации определяется по авторизованному верхнему меню (`a.logout` + имя в `a.account`), а не по URL кабинета.
7. **Фамилия покупателя валидируется как имя** (только буквы, точка, апостроф, дефис, пробел). Цифры в фамилии дают `Invalid format.` без явно подсвеченного поля — фикстура `customer_data` использует фамилию только из букв.
8. **Согласия обязательны:** чекбоксы `psgdpr` и `customer_privacy` нужны для отправки формы, иначе браузер молча не сабмитит HTML5-форму.

### Побочные эффекты на данных

* Товары в тестах администратора создаются с уникальными именами и удаляются в конце (`test_add_new_product_in_admin` чистит товар в фикстуре, `test_delete_product_from_admin_list` проверяет удаление на созданном товаре). Каталог после прогона остаётся в исходном состоянии: 19 демо-товаров.
* Регистрация создаёт по одному покупателю на тест (`email` вида `qa_auto_<метка_времени>@example.com`). Если нужна чистка — phpMyAdmin на `http://localhost:8888/` (`root` / `admin`):
  ```sql
  DELETE FROM ps_customer WHERE email LIKE 'qa_auto_%';
  ```
