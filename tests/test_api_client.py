from unittest.mock import MagicMock, patch

from src.api_client import _filter_vacancy_data, get_employers_data


def test_filter_vacancy_data():
    """Проверка корректности фильтрации сырых данных вакансии."""
    raw_item = {
        "id": "12345",
        "name": "Python Developer",
        "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
        "alternate_url": "https://hh.ru",
        "snippet": {"requirement": "Знание Django"},
    }

    result = _filter_vacancy_data(raw_item, emp_id=999)

    assert result["id"] == 12345
    assert result["employer_id"] == 999
    assert result["name"] == "Python Developer"
    assert result["salary_from"] == 100000
    assert result["salary_to"] == 150000
    assert result["currency"] == "RUR"
    assert result["url"] == "https://hh.ru"
    assert result["requirement"] == "Знание Django"


@patch("requests.get")
def test_get_employers_data_success(mock_get):
    """Успешный запрос данных о работодателе через API."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": "1740",
        "name": "Яндекс",
        "alternate_url": "https://hh.ru",
    }
    mock_get.return_value = mock_response

    result = get_employers_data([1740])

    assert len(result) == 1
    assert result[0]["name"] == "Яндекс"
    assert result[0]["id"] == 1740


@patch("requests.get")
@patch("os.path.exists")
@patch("builtins.open")
@patch("json.load")
def test_get_employers_data_fallback(mock_json_load, mock_open, mock_exists, mock_get):
    """Проверка перехода на резервный файл при ошибке 403 (Доступ ограничен)."""
    # Симулируем ошибку 403 от API
    mock_api_response = MagicMock()
    mock_api_response.status_code = 403
    mock_get.return_value = mock_api_response

    # Симулируем наличие резервного файла и его содержимое
    mock_exists.return_value = True
    mock_json_load.return_value = {
        "items": [
            {
                "employer": {
                    "id": "3529",
                    "name": "Сбер",
                    "alternate_url": "https://hh.ru",
                }
            }
        ]
    }

    result = get_employers_data([3529])

    assert len(result) == 1
    assert result[0]["id"] == 3529
    assert result[0]["name"] == "Сбер"
