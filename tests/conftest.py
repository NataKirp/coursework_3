import pytest


@pytest.fixture
def mock_db_config():
    """
    Фикстура с фейковыми параметрами подключения к БД.
    Удален ключ 'dbname', так как функция create_database сама управляет
    именем базы данных при подключении.
    """
    return {
        "host": "localhost",
        "user": "postgres",
        "password": "password",
        "port": 5432,
    }
