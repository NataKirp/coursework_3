import psycopg2


def create_database(db_name: str, params: dict) -> None:
    """Создает базу данных и таблицы для сохранения данных о вакансиях."""

    table_commands = (
        """
        CREATE TABLE IF NOT EXISTS employers (
            employer_id INT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            url TEXT
            )
        """,
        """
        CREATE TABLE IF NOT EXISTS vacancies (
            vacancy_id INT PRIMARY KEY,
            employer_id INT REFERENCES employers(employer_id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            salary_from INT,
            salary_to INT,
            currency VARCHAR(10),
            url TEXT,
            requirement TEXT
            )
        """,
    )
    # ON DELETE CASCADE - При удалении компанию из таблицы employers, PostgreSQL автоматически удалит все её вакансии
    # из таблицы vacancies, чтобы в базе не оставалось «мусора»

    conn = psycopg2.connect(dbname="postgres", **params)
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"DROP DATABASE IF EXISTS {db_name}")
    cur.execute(f"CREATE DATABASE {db_name}")

    cur.close()
    conn.close()

    conn = psycopg2.connect(dbname=db_name, **params)

    with conn.cursor() as cur:
        for table in table_commands:
            cur.execute(table)

    conn.commit()
    conn.close()
    print(f"База данных '{db_name}' и таблицы успешно созданы!")


def save_to_database(
    employers: list, vacancies: list, db_name: str, params: dict
) -> None:
    """Заполняет таблицы с данными о работодателях и вакансиях."""

    conn = psycopg2.connect(dbname=db_name, **params)

    with conn.cursor() as cur:
        for emp in employers:
            cur.execute(
                """
                INSERT INTO employers (employer_id, name, url)
                VALUES (%s, %s, %s)
                ON CONFLICT (employer_id) DO UPDATE
                SET name = EXCLUDED.name,
                    url = EXCLUDED.url
                """,
                (emp["id"], emp["name"], emp["url"]),
            )
        for vac in vacancies:
            cur.execute(
                """
                INSERT INTO vacancies (
                    vacancy_id, employer_id, name, salary_from, salary_to, currency, url, requirement
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING
                """,
                (
                    vac["id"],
                    vac["employer_id"],
                    vac["name"],
                    vac["salary_from"],
                    vac["salary_to"],
                    vac["currency"],
                    vac["url"],
                    vac["requirement"],
                ),
            )
    # ON CONFLICT (employer_id) DO UPDATE - При задвоении первичного ключа произйдет обновление полей, указнных в SET
    # ON CONFLICT (vacancy_id) DO UPDATE - При задвоении id вакансии ничего не произойдет,
    # т.к. описание вакансий обычно не меняется
    conn.commit()
    conn.close()
    print("Данные успешно сохранены в базу данных!")
