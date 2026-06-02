import os
import psycopg2
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}


def get_connection():
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        dbname=DB_CONFIG["dbname"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        cursor_factory=RealDictCursor,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n🚀 API đang chạy:")
    print("👉 http://127.0.0.1:8000/")
    print("👉 http://127.0.0.1:8000/orders")
    print("👉 http://127.0.0.1:8000/orders?last_order_id=0")
    print("👉 http://127.0.0.1:8000/docs\n")
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Sales API is running"}


@app.get("/orders")
def get_orders(last_order_id: int = Query(0)):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT
                order_id,
                customer_id,
                customer_name,
                address,
                created_at,
                order_status
            FROM source.orders
            WHERE order_id > %s
            ORDER BY order_id
            """,
            (last_order_id,),
        )

        orders = cur.fetchall()
        result = []

        for order in orders:
            cur.execute(
                """
                SELECT
                    order_line_id,
                    order_id,
                    product_name,
                    quantity,
                    unit_price
                FROM source.order_lines
                WHERE order_id = %s
                ORDER BY order_line_id
                """,
                (order["order_id"],),
            )

            order_lines = cur.fetchall()

            result.append(
                {
                    "order_id": order["order_id"],
                    "customer_id": order["customer_id"],
                    "customer_name": order["customer_name"],
                    "address": order["address"],
                    "created_at": order["created_at"],
                    "order_status": order["order_status"],
                    "order_lines": order_lines,
                }
            )

        return {
            "count": len(result),
            "orders": result,
        }

    except Exception as e:
        return {"error": str(e)}

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api_app:app", host="127.0.0.1", port=8000, reload=True)