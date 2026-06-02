from pathlib import Path
import os
import pandas as pd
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

BASE_DIR = Path(__file__).resolve().parent
CSV_DIR = BASE_DIR  / "csv"


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def load_orders_file(conn, file_path):
    df = pd.read_csv(file_path)

    rows = list(df[[
        "order_id",
        "customer_id",
        "customer_name",
        "full_address",
        "order_status",
        "order_created_at",
        "platform"
    ]].itertuples(index=False, name=None))

    sql = """
        INSERT INTO staging.stg_orders (
            order_id,
            customer_id,
            customer_name,
            address,
            order_status,
            created_at,
            data_source
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_id, data_source) DO NOTHING
    """

    cur = conn.cursor()
    execute_batch(cur, sql, rows, page_size=100)
    conn.commit()
    cur.close()

    print(f"Da doc {len(rows)} dong tu {file_path.name}")


def load_order_lines_file(conn, order_lines_file, orders_df):
    df_lines = pd.read_csv(order_lines_file)

    df_lines = df_lines.merge(
        orders_df[["order_id", "platform"]],
        on="order_id",
        how="left"
    )

    df_lines["platform"] = df_lines["platform"].fillna("UNKNOWN")

    rows = list(df_lines[[
        "order_line_id",
        "order_id",
        "product_name",
        "quantity",
        "unit_price",
        "platform"
    ]].itertuples(index=False, name=None))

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
    execute_batch(cur, sql, rows, page_size=200)
    conn.commit()
    cur.close()

    print(f"Da doc {len(rows)} dong tu {order_lines_file.name}")


def run_csv_to_stg():
    conn = get_connection()

    try:
        order_files = sorted(CSV_DIR.glob("orders*.csv"))
        order_line_files = sorted(CSV_DIR.glob("order_lines*.csv"))

        if not order_files:
            print("Khong tim thay file orders*.csv")
            return

        if not order_line_files:
            print("Khong tim thay file order_lines*.csv")
            return

        all_orders_df = []

        for file_path in order_files:
            df_orders = pd.read_csv(file_path)

            if "platform" not in df_orders.columns:
                df_orders["platform"] = "CSV"

            all_orders_df.append(df_orders)

            load_orders_file(conn, file_path)

        orders_df = pd.concat(all_orders_df, ignore_index=True)

        if "platform" not in orders_df.columns:
            orders_df["platform"] = "CSV"

        for file_path in order_line_files:
            load_order_lines_file(conn, file_path, orders_df)

        print("csv_to_stg xong.\n")

    except Exception as e:
        conn.rollback()
        print("Loi csv_to_stg:", e)
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    run_csv_to_stg()