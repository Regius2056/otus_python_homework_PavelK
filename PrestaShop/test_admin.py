def test_admin_login_logout(admin_dashboard):
    admin_dashboard.find(admin_dashboard.EMPLOYEE)

    login_page = admin_dashboard.logout()
    login_page.find(login_page.FORM)


def test_add_product(admin_products, product_name):
    admin_products.open().search(product_name)
    assert admin_products.has_product(product_name)


def test_delete_product(admin_products, product_name):
    admin_products.open().search(product_name)
    admin_products.delete_product(product_name)

    admin_products.open().search(product_name)
    assert not admin_products.has_product(product_name)
