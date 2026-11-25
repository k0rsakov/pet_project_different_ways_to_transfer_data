from pyspark.sql import SparkSession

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


spark = (
    SparkSession.builder.appName("transfer_data_from_pg_to_ch")
    .config(
        "spark.jars.packages",
        "org.postgresql:postgresql:42.7.14,com.clickhouse:clickhouse-jdbc:0.11.2",
    )
    .getOrCreate()
)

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

print(df.count())
