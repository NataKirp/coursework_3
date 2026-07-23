from typing import Any

import psycopg2


class DBManager:
    """Класс для чтения и анализа данных из БД PostgreSQL."""

    def __init__(self, config: dict):
        self.__config = config

    def _execute_query(self, query: str, params: tuple[Any, ...] | None = None) -> list:
        """
        Внутренний метод для безопасного выполнения SELECT запросов
        :param query: строка с SQL--запросом
        :param params: необязательный аргумент, в него передаются значения для фильтрации
        :return: список строк результатов
        """
        conn = psycopg2.connect(**self.__config)
        with conn.cursor() as cur:
            cur.execute(query, params)
            result = cur.fetchall()
            conn.close()
        return result

    # метод fetchall всегда возвращает данные в виде списка кортежей (списка строк)
    # [(колонки_строки_1), (колонки_строки_2), ...].

    def get_companies_and_vacancies_count(self) -> list:
        """Получает список всех компаний и количество вакансий у каждой компании."""
        query = """
            SELECT e.name, COUNT(*) FROM vacancies v
            JOIN employers e USING (employer_id)
            GROUP BY e.name
        """
        return self._execute_query(query)

    def get_all_vacancies(self) -> list:
        """
        Получает список всех вакансий с указанием названия компании, названия вакансии, зарплаты и ссылки на вакансию.
        """
        query = """
            SELECT e.name, v.name, v.salary_from, v.url
            FROM vacancies v
            JOIN employers e USING (employer_id)
            ORDER BY v.salary_from DESC
            """
        return self._execute_query(query)

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по вакансиям."""
        query = (
            "SELECT AVG(salary_from) FROM vacancies v WHERE v.salary_from IS NOT NULL"
        )
        res = self._execute_query(query)
        return round(float(res[0][0]), 2) if res and res[0][0] else 0.0

    def get_vacancies_with_higher_salary(self) -> list:
        """Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям."""
        query = """
            SELECT e.name, v.name, v.salary_from, v.url
            FROM vacancies v
            JOIN employers e USING (employer_id)
            WHERE v.salary_from > (SELECT AVG(salary_from) FROM vacancies)
            ORDER BY v.salary_from
        """
        return self._execute_query(query)

    def get_vacancies_with_keyword(self, keyword: str) -> list:
        """Получает список всех вакансий, в названии которых содержатся переданные в метод слова, например python."""
        query = """
            SELECT e.name, v.name, v.salary_from, v.url
            FROM vacancies v
            JOIN employers e USING (employer_id)
            WHERE v.name ILIKE %s
        """
        return self._execute_query(query, (f"%{keyword}%",))
