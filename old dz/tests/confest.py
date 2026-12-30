import pytest

@pytest.fixture(scope='session', autouse=True)
def setup_db():
    print('\n START DB')

    yield

    print('\n STOP DB')


@pytest.fixture(scope='session', autouse=True)
def setup_api(setup_db):
    print('\n START API')

    yield

    print('\n STOP API')