
import uuid

import polars as pl
import pyarrow as pa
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

df_pl = pl.read_database(
    query=SELECT_SQL,
    connection=pg_connection,
)

memory_usage_df_pg = df_pl.estimated_size() / 1024**2

print(f"Загружено строк: {df_pl.height} из PostgreSQL")
print(f"Объем DataFrame: {memory_usage_df_pg:.2f} MB")
print(df_pl.schema)

# UUID -> FixedSizeBinary(16), как ожидает ClickHouse
id_bytes = [
    (x if isinstance(x, uuid.UUID) else uuid.UUID(str(x))).bytes
    for x in df_pl["id"].to_list()
]

arrow_table = df_pl.drop("id").to_arrow()
arrow_table = arrow_table.add_column(
    0,
    "id",
    pa.array(id_bytes, type=pa.binary(16)),
)

clickhouse_client = get_clickhouse_client()

reset_users_table(client=clickhouse_client)

clickhouse_client.insert_arrow(
    table="users",
    arrow_table=arrow_table,
    database="default",
)

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
