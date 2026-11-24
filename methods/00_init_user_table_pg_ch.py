import clickhouse_connect
import duckdb
from handles.ch_handles import reset_users_table

con = duckdb.connect()
clickhouse_client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="click",
    password="click",
)

con.query(
    "ATTACH "
    "'dbname=postgres "
    "user=postgres "
    "host=localhost "
    "port=2345 "
    "password=postgres' "
    "AS db (TYPE postgres, SCHEMA 'public');"
)

con.query(
    """
    DROP TABLE IF EXISTS db.users;
    CREATE TABLE db.users
    (
       id UUID PRIMARY KEY,
       created_at TIMESTAMP,
       first_name VARCHAR,
       last_name VARCHAR,
       birthday TIMESTAMP,
       email VARCHAR,
       city VARCHAR
    );
    """
)

con.query(
    """
    INSTALL fakeit FROM community;
    LOAD fakeit;

    SET VARIABLE cnt_user = 1_000_000;

    INSERT INTO db.users
    SELECT
       uuid() AS id,
       TIMESTAMP '2024-01-01' + to_seconds(CAST(floor(random() * date_diff('second', TIMESTAMP '2024-01-01', TIMESTAMP '2025-01-01')) AS BIGINT)) AS created_at,
       fakeit_name_first() AS first_name,
       fakeit_name_last()  AS last_name,
       TIMESTAMP '1980-01-01' + to_seconds(CAST(floor(random() * date_diff('second', TIMESTAMP '1980-01-01', TIMESTAMP '2005-01-01')) AS BIGINT)) AS birthday,
       fakeit_contact_email() AS email,
       fakeit_address_city()  AS city
    FROM
       generate_series(1, getvariable('cnt_user'));
    """
)

con.close()

reset_users_table(client=clickhouse_client)
