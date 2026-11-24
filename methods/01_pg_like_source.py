import clickhouse_connect
from handles.ch_handles import reset_users_table

clickhouse_client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="click",
    password="click",
)

reset_users_table(client=clickhouse_client)

clickhouse_client.command(
    cmd="""
        INSERT INTO users
		SELECT
			*
		FROM postgresql(
		    'postgres:5432',
		    'postgres',
		    'users',
		    'postgres',
		    'postgres'
		)
		WHERE
			1=1
			AND created_at >= '2024-11-10'
			AND created_at < '2024-11-11';
        """
)

result = clickhouse_client.command(
    cmd="""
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

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
