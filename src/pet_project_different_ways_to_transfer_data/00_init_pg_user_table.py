import duckdb

con = duckdb.connect()

con.query(
	"ATTACH "
	"'dbname=postgres "
	"user=postgres "
	"host=localhost "
	"password=postgres' "
	"AS db (TYPE postgres, SCHEMA 'public');"
)

con.query(
	"""
	DROP TABLE IF EXISTS db.tbl;
	CREATE TABLE db.tbl
	(
		id INT8 PRIMARY KEY,
		name VARCHAR,
		email VARCHAR,
		city VARCHAR,
		country VARCHAR
	);
	"""
)

con.query(
	"""
	INSTALL fakeit FROM community;
	LOAD fakeit;
	
	SET VARIABLE cnt_user = 1_000_000;
	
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