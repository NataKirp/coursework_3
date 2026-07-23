import json
import os.path
import time
from typing import Any

import requests


def get_employers_data(employer_ids: list[int]) -> list[Any]:
    """Получает информацию о работодателях через API hh.ru."""
    employers = []
    headers = {"User-Agent": "HH-Vacancy-App/1.0 (kirpichnikova.nb@gmail.com)"}
    use_fallback = False

    print("Запрос данных о работодателях с сайта hh.ru...")
    for employer_id in employer_ids:
        url = f"https://api.hh.ru/employers/{employer_id}"
        try:
            response = requests.get(url, headers=headers, timeout=10)

            # Если запрос блокируется (403) или превышен лимит (429)
            if response.status_code in [403, 429]:
                print(f"Доступ ограничен (код {response.status_code}).")
                use_fallback = True
                break

            if response.status_code == 200:
                data = response.json()
                employers.append(
                    {
                        "id": int(data["id"]),
                        "name": data["name"],
                        "url": data["alternate_url"],
                    }
                )
            else:
                print(
                    f"Ошибка загрузки работодателя ID {employer_id}: {response.status_code}"
                )
                continue  # Пропускаем паузу и переходим к следующему ID

            time.sleep(
                0.25
            )  # Пауза 0.25 сек между запросами к компаниям (ограничения API)
        except requests.RequestException as e:
            print(f"Ошибка при запросе работодателя: {e}. Переходим на локальный файл.")
            use_fallback = True
            break

    # Резервный сценарий: если была ошибка доступа, берем данные из файла.
    if use_fallback or not employers:
        if os.path.exists(FALLBACK_FILE):
            print(
                f"Загрузка данных о работодателях из резервного файла {FALLBACK_FILE}..."
            )
            seen_ids = set()  # Множество для отслеживания дубликатов
            with open(FALLBACK_FILE, "r", encoding="utf-8") as f:
                file_data = json.load(f)
                items = file_data.get("items", [])

                for item in items:
                    emp = item.get("employer")  # Извлекаем внутренний словарь employer
                    if emp and "id" in emp:
                        emp_id = int(emp["id"])
                        if emp_id not in seen_ids:
                            seen_ids.add(emp_id)
                            employers.append(
                                {
                                    "id": emp_id,
                                    "name": emp["name"],
                                    "url": emp.get("alternate_url"),
                                }
                            )
            return employers
        else:
            print(f"Внимание: Резервный файл {FALLBACK_FILE} не найден!")
            return []

    return employers


FALLBACK_FILE = "data/hh_vacancies.json"


def _filter_vacancy_data(item: dict, emp_id: int) -> dict:
    """Вспомогательная функция для приведения вакансии к единому формату БД."""
    return {
        "id": int(item["id"]),
        "employer_id": emp_id,
        "name": item["name"],
        "salary_from": (item.get("salary") or {}).get("from"),
        "salary_to": (item.get("salary") or {}).get("to"),
        "currency": (item.get("salary") or {}).get("currency"),
        "url": item.get("alternate_url") or item.get("url"),
        "requirement": (
            item.get("snippet", {}).get("requirement")
            if isinstance(item.get("snippet"), dict)
            else item.get("requirement")
        ),
    }


def get_vacancies_data(employer_ids: list[int]) -> list[Any]:
    """Получает до 100 вакансий для каждого работодателя."""
    vacancies = []
    headers = {"User-Agent": "HH-Vacancy-App/1.0 (kirpichnikova.nb@gmail.com)"}
    use_fallback = False

    print("Запрос вакансий с сайта hh.ru...")
    for emp_id in employer_ids:
        url = "https://api.hh.ru/vacancies"
        params = {"employer_id": emp_id, "per_page": 100}
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)

            # Если запрос блокируется (403) или превышен лимит (429)
            if response.status_code in [403, 429]:
                print(f"Доступ ограничен (код {response.status_code}).")
                use_fallback = True
                break

            if response.status_code == 200:
                items = response.json().get(
                    "items", []
                )  # если вакансий нет, вернет пустой список

                for item in items:
                    vacancies.append(_filter_vacancy_data(item, emp_id))

            else:
                print(
                    f"Ошибка загрузки вакансий для компании ID {emp_id}: {response.status_code}"
                )
                continue  # Пропускаем паузу и переходим к следующей компании

            time.sleep(
                0.25
            )  # Пауза после обработки всех 100 вакансий текущей компании (ограничения API)
        except requests.RequestException as e:
            print(f"Ошибка при запросе вакансий: {e}. Переходим на локальный файл.")
            use_fallback = True
            break

    # Резервный сценарий: если была ошибка доступа, берем данные из файла.
    if use_fallback or not vacancies:
        if os.path.exists(FALLBACK_FILE):
            print(f"Загрузка данных о вакансиях из резервного файла {FALLBACK_FILE}...")
            with open(FALLBACK_FILE, "r", encoding="utf-8") as f:
                file_data = json.load(f)
                items = file_data.get("items", [])

                for item in items:
                    emp_data = item.get("employer")
                    emp_id = int(emp_data["id"])
                    vacancies.append(
                        _filter_vacancy_data(item, emp_id)
                    )  # Фильтруем и добавляем только нужные поля
                return vacancies
        else:
            print(f"Внимание: Резервный файл {FALLBACK_FILE} не найден!")
            return []

    return vacancies
