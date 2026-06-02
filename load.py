import os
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


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def load_dim_customer(conn):
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT
            customer_id,
            customer_name,
            address
        FROM staging.stg_orders
        WHERE customer_id IS NOT NULL
          AND customer_name IS NOT NULL
          AND TRIM(customer_name) <> ''
          AND address IS NOT NULL
          AND TRIM(address) <> '';
    """)

    rows = cur.fetchall()

    dim_rows = []

    for customer_id, customer_name, address in rows:
        parts = [p.strip() for p in str(address).split(",") if p.strip()]
        city = parts[-1].title() if parts else "Unknown"

        dim_rows.append((
            customer_id,
            customer_name,
            city
        ))

    if dim_rows:
        sql = """
            INSERT INTO dwh.dim_customer (
                customer_id,
                customer_name,
                city
            )
            VALUES (%s, %s, %s)
            ON CONFLICT (customer_id) DO NOTHING;
        """

        execute_batch(cur, sql, dim_rows, page_size=100)

    conn.commit()
    cur.close()

    print(f"Da load dim_customer: {len(dim_rows)} dong doc tu staging.")


def load_dim_product(conn):
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO dwh.dim_product (
            product_name
        )
        SELECT DISTINCT
            product_name
        FROM staging.stg_order_lines
        WHERE product_name IS NOT NULL
          AND TRIM(product_name) <> ''
        ON CONFLICT (product_name) DO NOTHING;
    """)

    inserted = cur.rowcount
    conn.commit()
    cur.close()

    print(f"Da load dim_product: {inserted if inserted != -1 else 0} dong moi.")


def load_fact_sales(conn):
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO dwh.fact_sales (
            order_line_id,
            order_id,
            customer_key,
            product_key,
            quantity,
            unit_price,
            sales_amount,
            order_status,
            created_at,
            data_source
        )
        SELECT
            l.order_line_id,
            l.order_id,
            c.customer_key,
            p.product_key,
            l.quantity,
            l.unit_price,
            l.quantity * l.unit_price AS sales_amount,
            o.order_status,
            o.created_at,
            o.data_source
        FROM staging.stg_order_lines l
        JOIN staging.stg_orders o
            ON l.order_id = o.order_id
           AND l.data_source = o.data_source
        JOIN dwh.dim_customer c
            ON o.customer_id = c.customer_id
        JOIN dwh.dim_product p
            ON l.product_name = p.product_name
        WHERE l.order_line_id IS NOT NULL
          AND l.data_source IS NOT NULL
          AND o.data_source IS NOT NULL
          AND l.quantity IS NOT NULL
          AND l.quantity > 0
          AND l.unit_price IS NOT NULL
          AND l.unit_price > 0
          AND o.order_status IS NOT NULL
          AND TRIM(o.order_status) <> ''
        ON CONFLICT (order_line_id, data_source) DO NOTHING;
    """)

    inserted = cur.rowcount
    conn.commit()
    cur.close()

    print(f"Da load fact_sales: {inserted if inserted != -1 else 0} dong moi.")


def run_load():
    conn = get_connection()

    try:
        load_dim_customer(conn)
        load_dim_product(conn)
        load_fact_sales(conn)
        print("load xong.\n")

    except Exception as e:
        conn.rollback()
        print("Loi load:", e)
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    run_load()