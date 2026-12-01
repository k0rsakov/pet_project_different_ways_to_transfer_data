import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from methods.handles.ch_handles import (
    get_clickhouse_client,
    get_current_state_users_table,
    reset_users_table,
)

SELECT_SQL = """
SELECT
	id,
	created_at,
	first_name,
	last_name,
	birthday,
	email,
	city
FROM
	users
WHERE
	1=1
	AND created_at > '2024-11-10'
	AND created_at < '2024-11-11'
"""


url = URL.create(
    drivername="postgresql+psycopg",
    host="localhost",
    port=5432,
    username="postgres",
    password="postgres",
    database="postgres",
)

pg_connection = create_engine(url)


df_pg = pd.read_sql_query(
    sql=SELECT_SQL,
    con=pg_connection,
)

memory_usage_df_pg = df_pg.memory_usage(deep=True).sum() / 1024 ** 2

# noinspection string-format
print(f"DataFrame занимает {memory_usage_df_pg:.2f} MB")

print(f"Загружено строк: {len(df_pg)} из PostgreSQL")

clickhouse_client = get_clickhouse_client()

reset_users_table(client=clickhouse_client)

clickhouse_client.insert_df(
    table="users",
    df=df_pg,
    database="default",
)

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
