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

def build_sales_by_city(conn):
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE mart.mart_sales_by_city;")

    cur.execute("""
        INSERT INTO mart.mart_sales_by_city (
            city,
            total_orders,
            total_quantity,
            total_sales
        )
        SELECT
            c.city,
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.quantity) AS total_quantity,
            SUM(f.sales_amount) AS total_sales
        FROM dwh.fact_sales f
        JOIN dwh.dim_customer c
            ON f.customer_key = c.customer_key
        WHERE f.order_status = 'DELIVERED'
        GROUP BY c.city
    """)

    conn.commit()
    cur.close()
    print("Da build mart.mart_sales_by_city")


def build_sales_by_platform(conn):
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE mart.mart_sales_by_platform;")

    cur.execute("""
        INSERT INTO mart.mart_sales_by_platform (
            platform,
            total_orders,
            total_sales,
            sales_percent
        )
        SELECT
            data_source AS platform,
            COUNT(DISTINCT order_id) AS total_orders,
            SUM(sales_amount) AS total_sales,
            ROUND(
                100.0 * SUM(sales_amount)
                / SUM(SUM(sales_amount)) OVER (),
                2
            ) AS sales_percent
        FROM dwh.fact_sales
        WHERE order_status = 'DELIVERED'
        GROUP BY data_source
    """)

    conn.commit()
    cur.close()

    print("Da build mart.mart_sales_by_platform")





def build_product_platform(conn):
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE mart.mart_product_platform;")

    cur.execute("""
        INSERT INTO mart.mart_product_platform (
            product_name,
            platform,
            total_orders,
            total_sales,
            product_platform_percent
        )
        SELECT
            p.product_name,
            f.data_source,
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.sales_amount) AS total_sales,
            ROUND(
                100.0 * SUM(f.sales_amount)
                / SUM(SUM(f.sales_amount))
                    OVER (PARTITION BY p.product_name),
                2
            ) AS product_platform_percent
        FROM dwh.fact_sales f
        JOIN dwh.dim_product p
            ON f.product_key = p.product_key
        WHERE f.order_status = 'DELIVERED'
        GROUP BY
            p.product_name,
            f.data_source
    """)

    conn.commit()
    cur.close()

    print("Da build mart.mart_product_platform")

def build_sales_by_customer(conn):
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE mart.mart_sales_by_customer;")

    cur.execute("""
        INSERT INTO mart.mart_sales_by_customer (
            customer_id,
            customer_name,
            city,
            total_orders,
            total_quantity,
            total_sales
        )
        SELECT
            c.customer_id,
            c.customer_name,
            c.city,
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.quantity) AS total_quantity,
            SUM(f.sales_amount) AS total_sales
        FROM dwh.fact_sales f
        JOIN dwh.dim_customer c
            ON f.customer_key = c.customer_key
        WHERE f.order_status = 'DELIVERED'
        GROUP BY
            c.customer_id,
            c.customer_name,
            c.city
    """)

    conn.commit()
    cur.close()
    print("Da build mart.mart_sales_by_customer")

def build_sales_by_product(conn):
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE mart.mart_sales_by_product;")

    cur.execute("""
        INSERT INTO mart.mart_sales_by_product (
            product_name,
            total_orders,
            total_quantity,
            total_sales
        )
        SELECT
            p.product_name,
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.quantity) AS total_quantity,
            SUM(f.sales_amount) AS total_sales
        FROM dwh.fact_sales f
        JOIN dwh.dim_product p
            ON f.product_key = p.product_key
        WHERE f.order_status = 'DELIVERED'
        GROUP BY p.product_name
    """)

    conn.commit()
    cur.close()
    print("Da build mart.mart_sales_by_product")

def build_sales_by_status(conn):
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE mart.mart_sales_by_status;")

    cur.execute("""
        INSERT INTO mart.mart_sales_by_status (
            order_status,
            total_orders,
            total_quantity,
            total_sales
        )
        SELECT
            f.order_status,
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.quantity) AS total_quantity,
            SUM(f.sales_amount) AS total_sales
        FROM dwh.fact_sales f
        GROUP BY f.order_status
    """)

    conn.commit()
    cur.close()
    print("Da build mart.mart_sales_by_status")
def run_build_mart():
    conn = get_connection()

    try:
        build_sales_by_city(conn)
        build_sales_by_customer(conn)
        build_sales_by_product(conn)
        build_sales_by_status(conn)

        build_sales_by_platform(conn)
        build_product_platform(conn)

        print("Build mart xong.\n")

    except Exception as e:
        conn.rollback()
        print("Loi build_mart:", e)

    finally:
        conn.close()

if __name__ == "__main__":
    run_build_mart()