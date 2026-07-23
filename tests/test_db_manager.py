from unittest.mock import MagicMock, patch

from src.db_manager import DBManager


@patch("psycopg2.connect")
def test_db_manager_get_avg_salary(mock_connect, mock_db_config):
    """Тестирование метода расчета средней зарплаты в DBManager."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    # Симулируем ответ от БД: кортеж внутри списка [(содержимое_колонки,)]
    mock_cursor.fetchall.return_value = [(150000.00,)]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    manager = DBManager(mock_db_config)
    avg_salary = manager.get_avg_salary()

    assert avg_salary == 150000.00
    mock_cursor.execute.assert_called_with(
        "SELECT AVG(salary_from) FROM vacancies v WHERE v.salary_from IS NOT NULL", None
    )


@patch("psycopg2.connect")
def test_db_manager_get_vacancies_with_keyword(mock_connect, mock_db_config):
    """Тестирование поиска по ключевому слову с плейсхолдером %."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("Яндекс", "Python разработчик", 120000, "https://hh.ru")
    ]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value = mock_conn

    manager = DBManager(mock_db_config)
    result = manager.get_vacancies_with_keyword("python")

    assert len(result) == 1
    assert result[0][1] == "Python разработчик"
    # Проверяем, что параметры строки подставились в кортеж безопасности %keyword%
    mock_cursor.execute.assert_called_with(
        mock_cursor.execute.call_args[0][0], ("%python%",)
    )
