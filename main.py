from src.api_client import get_employers_data, get_vacancies_data
from src.constants import EMPLOYER_IDS

if __name__ == '__main__':
    print("Получение данных с сайта hh.ru...")
    # employers_data = get_employers_data(EMPLOYER_IDS)
    # print(employers_data)
    vacancies_data = get_vacancies_data(EMPLOYER_IDS)
    print(vacancies_data)