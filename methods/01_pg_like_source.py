from handles.ch_handles import (
    get_clickhouse_client,
    get_current_state_users_table,
    reset_users_table,
)

clickhouse_client = get_clickhouse_client()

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

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
