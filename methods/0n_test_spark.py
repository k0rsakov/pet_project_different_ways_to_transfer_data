from pyspark.sql import SparkSession

from methods.handles.ch_handles import (
    get_clickhouse_client,
    get_current_state_users_table,
    reset_users_table,
)

SELECT_SQL = """
SELECT
    id::text,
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


spark = (
    SparkSession.builder.appName("transfer_data_from_pg_to_ch")
    .config(
        "spark.jars.packages",
        "org.postgresql:postgresql:42.7.14,"
        "com.clickhouse:clickhouse-jdbc-all:0.9.8",
    )
    .getOrCreate()
)


# PostgreSQL -> Spark DataFrame
df = (
    spark.read.format("jdbc")
    .option(
        key="url",
        value="jdbc:postgresql://localhost:2345/postgres?user=postgres&password=postgres",
    )
    .option(key="driver", value="org.postgresql.Driver")
    .option(key="query", value=SELECT_SQL)
    .option(key="fetchsize", value="1000")
    .load()
)

df.printSchema()

print(f"Количество строк в Spark DataFrame: {df.count()}")


# Spark DataFrame -> ClickHouse
CH_URL = "jdbc:clickhouse://localhost:8123/default?user=click&password=click"


clickhouse_client = get_clickhouse_client()

reset_users_table(client=clickhouse_client)

(
    df.write.format("jdbc")
    .option("url", CH_URL)
    .option("driver", "com.clickhouse.jdbc.DriverV1")
    .option("dbtable", "default.users")
    .option("batchsize", "10000")
    .option("numPartitions", "1")
    .mode("append")
    .save()
)


result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
