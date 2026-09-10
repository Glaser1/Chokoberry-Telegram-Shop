import json
import pathlib

import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values

from src.config import config

items_data_path = pathlib.Path(__file__).parent / "items_data.json"

# print(items_data_path)

db_config = {**config.db.pg.model_dump()}

db_url = f"postgresql://{db_config['user']}:{db_config['password'].get_secret_value()}@{db_config['host']}:{db_config['port']}/{db_config['name']}"
print(db_url)
tablename = "products"

with open(items_data_path, "r") as file:
    data = json.load(file)
    print(f"{data=}")


db_conn = psycopg2.connect(db_url)

try:
    with db_conn.cursor() as cur:
        sql = sql.SQL("""
                      INSERT INTO {} (name, description, price, weight, ingredients, macros
                      )
                      VALUES %s
                      """).format(sql.Identifier(tablename))

        values = [
            (
                item["name"],
                item["description"],
                item["price"],
                item["weight"],
                json.dumps(item["ingredients"], ensure_ascii=False),
                json.dumps(item.get("macros"), ensure_ascii=False),
            )
            for item in data
        ]

        execute_values(cur, sql, values)

    db_conn.commit()

finally:
    db_conn.close()
