import duckdb

from methods.handles.ch_handles import (
    get_clickhouse_client,
    get_current_state_users_table,
    reset_users_table,
)

clickhouse_client = get_clickhouse_client()

reset_users_table(client=clickhouse_client)

con = duckdb.connect()

con.execute(
    """
	INSTALL postgres;
	LOAD postgres;
	
	INSTALL clickhouse_scanner FROM community;
	LOAD clickhouse_scanner;
	
	SET TimeZone = 'UTC'
	"""
)

con.execute(
    "ATTACH "
    "'dbname=postgres "
    "user=postgres "
    "host=localhost "
    "port=5432 "
    "password=postgres' "
    "AS pg (TYPE postgres, SCHEMA 'public');"
)

con.execute(
    "ATTACH "
    "'host=localhost "
    "port=9000 "
    "user=click "
    "password=click "
    "database=default' "
    "AS ch (TYPE clickhouse);"
)

con.execute(
    """
    INSERT INTO ch.default.users
    SELECT
        id,
        created_at,
        first_name,
        last_name,
        birthday,
        email,
        city
    FROM
        pg.public.users
    WHERE
        1=1
        AND created_at > '2024-11-10'
        AND created_at < '2024-11-11'
    """
)

con.close()

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
