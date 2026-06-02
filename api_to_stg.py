import os
import requests
import psycopg2
from psycopg2.extras import execute_batch
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

API_URL = "http://localhost:8000/orders"
DATA_SOURCE = "API_WEB"


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_last_order_id(conn):
    cur = conn.cursor()
    cur.execute("""
        SELECT COALESCE(MAX(order_id), 0)
        FROM staging.stg_orders
        WHERE data_source = %s
    """, (DATA_SOURCE,))
    last_id = cur.fetchone()[0]
    cur.close()
    return last_id


def extract_from_api(last_order_id):
    response = requests.get(
        API_URL,
        params={"last_order_id": last_order_id},
        timeout=30
    )
    response.raise_for_status()
    data = response.json()
    return data["orders"]


def load_stg_orders(conn, orders):
    if not orders:
        print("Khong co order moi tu API.")
        return

    order_rows = []

    for order in orders:
        order_rows.append((
            order["order_id"],
            order["customer_id"],
            order["customer_name"],
            order["address"],
            order["created_at"],
            order["order_status"],
            DATA_SOURCE
        ))

    sql = """
        INSERT INTO staging.stg_orders (
            order_id,
            customer_id,
            customer_name,
            address,
            created_at,
            order_status,
            data_source
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_id, data_source) DO NOTHING
    """

    cur = conn.cursor()
    execute_batch(cur, sql, order_rows, page_size=100)
    conn.commit()
    cur.close()

    print(f"Da load {len(order_rows)} orders vao staging.stg_orders.")


def load_stg_order_lines(conn, orders):
    if not orders:
        print("Khong co order line moi tu API.")
        return

    line_rows = []

    for order in orders:
        for line in order.get("order_lines", []):
            line_rows.append((
                line["order_line_id"],
                line["order_id"],
                line["product_name"],
                line["quantity"],
                line["unit_price"],
                DATA_SOURCE
            ))

    if not line_rows:
        print("Khong co order_lines hop le.")
        return

    sql = """
        INSERT INTO staging.stg_order_lines (
            order_line_id,
            order_id,
            product_name,
            quantity,
            unit_price,
            data_source
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_line_id, data_source) DO NOTHING
    """

    cur = conn.cursor()
    execute_batch(cur, sql, line_rows, page_size=200)
    conn.commit()
    cur.close()

    print(f"Da load {len(line_rows)} order_lines vao staging.stg_order_lines.")


def run_api_to_staging():
    conn = get_connection()

    try:
        last_order_id = get_last_order_id(conn)
        print(f"Last order id trong staging cua {DATA_SOURCE}:", last_order_id)

        orders = extract_from_api(last_order_id)
        print("So order moi lay tu API:", len(orders))

        load_stg_orders(conn, orders)
        load_stg_order_lines(conn, orders)

        print("Load API -> staging xong.")

    except Exception as e:
        conn.rollback()
        print("Loi api_to_stg:", e)
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    run_api_to_staging()