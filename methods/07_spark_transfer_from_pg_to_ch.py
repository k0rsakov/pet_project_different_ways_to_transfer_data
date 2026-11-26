from pyspark.sql import SparkSession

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

PG_URL = "jdbc:postgresql://localhost:5432/postgres?user=postgres&password=postgres"
CH_URL = "jdbc:clickhouse://localhost:8123/default?user=click&password=click"

spark = (
    SparkSession.builder.appName("transfer_data_from_pg_to_ch")
    .config(
        "spark.jars.packages",
        "org.postgresql:postgresql:42.7.14,com.clickhouse:clickhouse-jdbc-all:0.9.8",
    )
    .config("spark.sql.session.timeZone", "UTC")
    .getOrCreate()
)

"""
PostgreSQL хранит timestamp без часового пояса, а ClickHouse хранит DateTime в UTC.
Поэтому указываем время как UTC, чтобы не было сдвига на локальную таймзону.
"""
spark._jvm.java.util.TimeZone.setDefault(
    spark._jvm.java.util.TimeZone.getTimeZone("UTC")
)


# PostgreSQL -> Spark DataFrame
df = (
    spark.read.format("jdbc")
    .option(key="url", value=PG_URL)
    .option(key="driver", value="org.postgresql.Driver")
    .option(key="query", value=SELECT_SQL)
    .load()
)

df.printSchema()

print(f"\nКоличество строк в Spark DataFrame: {df.count()}")

# Spark DataFrame -> ClickHouse
clickhouse_client = get_clickhouse_client()

reset_users_table(client=clickhouse_client)

(
    df.write.format("jdbc")
    .option(key="url", value=CH_URL)
    .option(key="driver", value="com.clickhouse.jdbc.DriverV1")
    .option(key="dbtable", value="default.users")
    .mode("append")
    .save()
)

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"\n🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
