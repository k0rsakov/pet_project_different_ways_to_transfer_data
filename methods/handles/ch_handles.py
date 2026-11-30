import clickhouse_connect
import pandas as pd
from clickhouse_connect.driver.httpclient import HttpClient


def get_clickhouse_client(
    host: str = "localhost",
    port: int = 8123,
    username: str = "click",
    password: str = "click",
) -> HttpClient:
    """
    Функция для получения ClickHouse клиента.

    Создаётся default-клиент для работы с ClickHouse через Docker.
    В prod скрыть `password`.
    :param host: Хост; default "localhost".
    :param port: Порт; default 8123.
    :param username: Логин; default "click".
    :param password: Пароль; default "click".
    :return:
    """
    return clickhouse_connect.get_client(
        host=host,
        port=port,
        username=username,
        password=password,
    )


def reset_users_table(client: HttpClient) -> None:
    """
    Пересоздаёт приёмную таблицу users в ClickHouse (DROP + CREATE).

    :param client: Клиент ClickHouse.
    :return: Ничего не возвращает, выполняет SQL-код.
    """
    client.command(cmd="DROP TABLE IF EXISTS users")
    client.command(
        cmd="""
        CREATE TABLE users
        (
            id UUID,
	        created_at DateTime,
	        first_name String,
	        last_name String,
	        birthday DateTime,
	        email String,
	        city String
        )
        ENGINE = MergeTree
        ORDER BY created_at
        """
    )
    print("🫂 Таблица users в ClickHouse пересоздана")


def get_current_state_users_table(client: HttpClient) -> pd.DataFrame:
    """
    Получение актуального состояния по количеству строк в ClickHouse.

    :param client: Клиент ClickHouse.
    :return: Ничего не возвращает, выполняет SQL-код.
    """
    r = client.query_df(
        query="""
		SELECT
			date_trunc('day', created_at) AS date_day,
			count(id) AS cnt_user
		FROM
			users
		WHERE
			1=1
		GROUP BY 1
		ORDER BY 1
		"""
    )

    return r


def reset_pg_source_users_table(client: HttpClient) -> None:
    """
    Пересоздаёт таблицу-источник из PostgreSQL в ClickHouse (DROP + CREATE).

    :param client: Клиент ClickHouse.
    :return: Ничего не возвращает, выполняет SQL-код.
    """
    client.command(cmd="DROP TABLE IF EXISTS pg_source_users")
    client.command(
        cmd="""
	        CREATE TABLE pg_source_users 
		    (
		        id UUID,
		        created_at DateTime,
		        first_name String,
		        last_name String,
		        birthday DateTime,
		        email String,
		        city String
		    )
		    ENGINE = PostgreSQL(
		        'postgres:5432',
		        'postgres',
		        'users',
		        'postgres',
		        'postgres'
		    )
	        """
    )

    print("🧑‍🧒 Таблица pg_source_users в ClickHouse пересоздана")
