from pathlib import Path

from pyspark.sql import SparkSession

from methods.handles.ch_handles import (
    get_clickhouse_client,
    get_current_state_users_table,
    reset_users_table,
)

DIALECT_JAR = str(
    Path(__file__).resolve().parent / "spark_jars" / "clickhouse-dialect.jar"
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

PG_URL = "jdbc:postgresql://localhost:2345/postgres?user=postgres&password=postgres"
CH_URL = "jdbc:clickhouse://localhost:8123/default?user=click&password=click"

spark = (
    SparkSession.builder.config("spark.jars", DIALECT_JAR)
    .config(
        "spark.jars.packages",
        "org.postgresql:postgresql:42.7.14,com.clickhouse:clickhouse-jdbc:0.11.2",
    )
    .config("spark.sql.session.timeZone", "UTC")
    # clickhouse-jdbc требует Guava >= 31, а Spark 3.5 грузит свою Guava 14.
    # userClassPathFirst отдаёт приоритет загруженным jar перед jar'ами Spark.
    .config("spark.driver.userClassPathFirst", "true")
    .config("spark.executor.userClassPathFirst", "true")
    .getOrCreate()
)

# JDBC-драйверы (PostgreSQL/ClickHouse) берут таймзону из JVM по умолчанию (здесь MSK).
# Ставим UTC, чтобы naive timestamp (timestamp without time zone) не сдвигался на 3 часа.
spark._jvm.java.util.TimeZone.setDefault(
    spark._jvm.java.util.TimeZone.getTimeZone("UTC")
)

# Регистрируем диалект ClickHouse: без него Spark не знает тип UUID (Types.OTHER).
jdbc_dialects_cls = getattr(spark._jvm.org.apache.spark.sql.jdbc, "JdbcDialects$")
jdbc_dialects = getattr(jdbc_dialects_cls, "MODULE$")
jdbc_dialects.registerDialect(spark._jvm.clickhouse.ClickHouseDialect())

df_pg = (
    spark.read.format("jdbc")
    .option("url", PG_URL)
    .option("driver", "org.postgresql.Driver")
    .option("query", SELECT_SQL)
    .load()
)

print(f"Загружено строк: {df_pg.count()} из PostgreSQL")

clickhouse_client = get_clickhouse_client()

reset_users_table(client=clickhouse_client)
df_check = (
    spark.read.format("jdbc")
    .option("url", CH_URL)
    .option("driver", "com.clickhouse.jdbc.ClickHouseDriver")
    .option("dbtable", "users")
    .load()
)
df_check.printSchema()
(
    df_pg.write.format("jdbc")
    .option("url", CH_URL)
    .option("driver", "com.clickhouse.jdbc.ClickHouseDriver")
    .option("dbtable", "default.users")
    .mode("append")
    .save()
)

spark.stop()

result = get_current_state_users_table(client=clickhouse_client)

clickhouse_client.close()

print(f"🚅 Количество пользователей после трансфера в ClickHouse таблице:\n{result}")
