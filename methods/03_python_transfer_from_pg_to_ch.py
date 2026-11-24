import clickhouse_connect
import psycopg

from methods.handles.ch_handles import get_current_state_users_table, reset_users_table


clickhouse_client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="click",
    password="click",
)
"""
PostgreSQL хранит timestamp без часового пояса, а ClickHouse хранит DateTime в UTC.
Поэтому указываем время как UTC, чтобы не было сдвига на локальную таймзону.
"""
clickhouse_connect.common.set_setting(name="naive_datetime_insert", value="server")

reset_users_table(client=clickhouse_client)

COLUMNS = ["id", "created_at", "first_name", "last_name", "birthday", "email", "city"]
BATCH_SIZE = 1000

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

total = 0
with (
    psycopg.connect(
        host="localhost",
        port=2345,
        user="postgres",
        password="postgres",
        dbname="postgres",
    ) as pg,
    pg.cursor() as cur,
):
    cur.execute(query=SELECT_SQL)
    while True:
        batch = cur.fetchmany(size=BATCH_SIZE)
        if not batch:
            break
        clickhouse_client.insert(table="users", data=batch, column_names=COLUMNS)
        total += len(batch)

print(f"Загружено строк: {total} из PostgreSQL")

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
