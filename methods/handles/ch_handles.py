"""ClickHouse вспомогательные функции для методов переноса данных."""

from clickhouse_connect.driver.httpclient import HttpClient


def reset_users_table(client) -> None:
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


def reset_pg_source_users_table(client) -> None:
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


def get_current_state_users_table(client: HttpClient) -> list[str, str]:
    """
        Получение актуального состояния по количеству строк в ClickHouse.

    :param client: Клиент ClickHouse.
    :return: Ничего не возвращает, выполняет SQL-код.
    """
    r = client.query_df(
        query="""
		SELECT
			date_trunc('day', created_at) AS dc,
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
