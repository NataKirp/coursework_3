import os

from dotenv import load_dotenv

from src.api_client import get_employers_data, get_vacancies_data
from src.constants import EMPLOYER_IDS
from src.db_constructor import create_database, save_to_database
from src.db_manager import DBManager

load_dotenv()

DB_CONFIG = {
    'user': os.getenv('POSTGRES_USER'),
    'password': os.getenv('POSTGRES_PASSWORD'),
    'host': os.getenv('POSTGRES_HOST'),
    'port': os.getenv('POSTGRES_PORT')
}

TARGET_DB_NAME = 'hh_vacancies'


def main():
    print("\n=== Инициализация базы данных PostgreSQL ===")
    create_database(TARGET_DB_NAME, DB_CONFIG)

    print("\n=== Получение данных с сайта hh.ru ===")
    employers_data = get_employers_data(EMPLOYER_IDS)
    vacancies_data = get_vacancies_data(EMPLOYER_IDS)

    print("\n=== Запись данных в базу ===")
    save_to_database(employers_data, vacancies_data, TARGET_DB_NAME, DB_CONFIG)

    print("\n=== Статистика по компаниям ===")
    db_config_with_name = {**DB_CONFIG, 'dbname': TARGET_DB_NAME}
    db_manager = DBManager(db_config_with_name)

    print("\n1. Список компаний и количество вакансий:")
    companies = db_manager.get_companies_and_vacancies_count()
    for comp, count in companies:
        print(f" - {comp}: {count} вакансий")

    print("\n2. Список всех вакансий:")
    vacancies = db_manager.get_all_vacancies()
    for comp, vac, salary, url in vacancies:
        print(f" - [{comp}] {vac} | ЗП от: {salary} руб. | Ссылка: {url}")

    avg_salary = db_manager.get_avg_salary()
    print(f"\n3. Средняя начальная зарплата по базе: {avg_salary} руб.")

    print("\n4. Вакансии с зарплатой выше средней:")
    highly_paid_vacancies = db_manager.get_vacancies_with_higher_salary()
    for comp, vac, salary, url in highly_paid_vacancies:
        print(f" - [{comp}] {vac} | ЗП от: {salary} руб. | Ссылка: {url}")

    keyword = "Python"
    print(f"\n5. Поиск вакансий по ключевому слову '{keyword}':")
    keyword_vacancies = db_manager.get_vacancies_with_keyword(keyword)
    if keyword_vacancies:
        for comp, vac, salary, url in keyword_vacancies:
            print(f" - [{comp}] {vac} | ЗП от: {salary} руб. | Ссылка: {url}")
    else:
        print(f" - Вакансий по ключевому слову '{keyword}' не найдено.")


if __name__ == '__main__':
    main()
