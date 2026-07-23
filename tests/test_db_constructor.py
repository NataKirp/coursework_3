from unittest.mock import MagicMock, patch

from src.db_constructor import create_database


@patch("psycopg2.connect")
def test_create_database(mock_connect, mock_db_config):
    """Проверка вызова команд создания базы данных и таблиц."""

    # Создаем моки для соединения и курсора
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    # Настраиваем поведение для обычного вызова cur = conn.cursor()
    mock_conn.cursor.return_value = mock_cursor

    # Настраиваем поведение для контекстного менеджера с курсором: with conn.cursor() as cur
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

    # Передаем настроенное соединение при любом вызове psycopg2.connect
    mock_connect.return_value = mock_conn

    # Запускаем тестируемую функцию
    create_database("test_hh_db", mock_db_config)

    # Проверяем, что были выполнены SQL-команды
    # 1. DROP DATABASE
    # 2. CREATE DATABASE
    # 3. Таблица employers
    # 4. Таблица vacancies
    assert mock_cursor.execute.call_count == 4

    # Проверяем, что транзакция была зафиксирована, а соединения закрыты
    assert mock_conn.commit.call_count == 1
    assert mock_conn.close.call_count == 2
