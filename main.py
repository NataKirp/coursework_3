import os

from dotenv import load_dotenv

from src.api_client import get_employers_data, get_vacancies_data
from src.constants import EMPLOYER_IDS
from src.db_constructor import create_database, save_to_database

load_dotenv()

DB_CONFIG = {
    'user': os.getenv('POSTGRES_USER'),
    'password': os.getenv('POSTGRES_PASSWORD'),
    'host': os.getenv('POSTGRES_HOST'),
    'port': os.getenv('POSTGRES_PORT')
}

TARGET_DB_NAME = 'hh_vacancies'


def main():
    print("=== Инициализация базы данных ===")
    create_database(TARGET_DB_NAME, DB_CONFIG)
    print("\n=== Получение данных с сайта hh.ru ===")
    employers_data = get_employers_data(EMPLOYER_IDS)
    vacancies_data = get_vacancies_data(EMPLOYER_IDS)
    print("\n=== Запись данных в базу ===")
    save_to_database(employers_data, vacancies_data, TARGET_DB_NAME, DB_CONFIG)

if __name__ == '__main__':
    main()