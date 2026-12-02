# Разные способы трансфера из OLTP → OLAP

- ✉️ Вопросы, обучение, консультации по Data Engineering — пиши в
  личку: https://korsak0v.notion.site/Data-Engineer-185c62fdf79345eb9da9928356884ea0
- 💥 Аналог Notion (если не работает ссылка выше) — https://www.dataengineers.pro/mentors/korsakov-ivan
- [Видео](https://youtu.be/) — https://youtu.be/

## О видео


## О проекте

Запуск виртуального окружения для работы:

```bash
uv sync
```

Для запуска контейнеров с PostgreSQL и ClickHouse, выполните команду:

```bash
docker-compose up -d
```

### Как воссоздать демо-стенд

1) Создать виртуальное окружение через `uv`
2) Поднять инфраструктуру через Docker
3) Выполнить код [00_init_user_table_pg_ch.py](methods/00_init_user_table_pg_ch.py)
    - Можете параметризировать его самостоятельно
    - У вас будут созданы все таблицы необходимые для исследования
4) Создать подключение к БД через DBeaver или другой обозреватель
5) Выполнять примеры с `01 ... 07` в любом порядке. Все примеры изолированы и независимы.

## Полезные ссылки

- Мои видео:
  - [Лучший пет-проект для дата-инженера (The best pet-project for a data-engineer)](https://youtu.be/MQPHgUQvKnI)
  - [DuckDB: Ультимативный гайд за 2 часа. Полное погружение](https://youtu.be/9L63L__fX0k)
- Общие ссылки:
  - https://clickhouse.com/docs/reference/functions/table-functions/postgresql
  - https://clickhouse.com/docs/reference/engines/table-engines/integrations/postgresql
  - https://mvnrepository.com/artifact/org.postgresql/postgresql/42.7.14
  - https://mvnrepository.com/artifact/com.clickhouse/clickhouse-jdbc/0.9.8
  - https://duckdb.org/
