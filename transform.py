import os
import psycopg2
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


def transform_stg_orders(conn):
    cur = conn.cursor()

    cur.execute("""
        UPDATE staging.stg_orders
        SET
            customer_name = INITCAP(TRIM(customer_name)),
            address = TRIM(address),
            order_status = UPPER(TRIM(order_status))
        WHERE customer_name IS NOT NULL
           OR address IS NOT NULL
           OR order_status IS NOT NULL;
    """)

    updated = cur.rowcount
    conn.commit()
    cur.close()

    print(f"Da chuan hoa staging.stg_orders: {updated} dong.")


def transform_stg_order_lines(conn):
    cur = conn.cursor()

    cur.execute("""
        UPDATE staging.stg_order_lines
        SET
            product_name = INITCAP(TRIM(product_name))
        WHERE product_name IS NOT NULL;
    """)

    updated = cur.rowcount
    conn.commit()
    cur.close()

    print(f"Da chuan hoa staging.stg_order_lines: {updated} dong.")


def run_transform():
    conn = get_connection()

    try:
        transform_stg_orders(conn)
        transform_stg_order_lines(conn)

        print("transform xong.\n")

    except Exception as e:
        conn.rollback()
        print("Loi transform:", e)
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    run_transform()