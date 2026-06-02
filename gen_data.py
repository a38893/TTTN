import random
import time
import psycopg2
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT")),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

PRODUCTS = [
    ("Laptop", 15000000),
    ("Mouse", 250000),
    ("Keyboard", 600000),
    ("Monitor", 3500000),
    ("Headphone", 1200000),
    ("Phone", 12000000),
    ("Tablet", 8000000),
    ("Camera", 10000000),
    ("Speaker", 2000000),
    ("Smartwatch", 5000000)
]

ORDER_STATUSES = [
    "DELIVERED",
    "SHIPPING",
    "CANCELLED",
    "CONFIRMED",
    "PENDING"
]

CUSTOMERS = [
    {"customer_id": 1, "customer_name": "Nguyen Van An"},
    {"customer_id": 2, "customer_name": "Tran Thi Binh"},
    {"customer_id": 3, "customer_name": "Le Van Chi"},
    {"customer_id": 4, "customer_name": "Pham Thi Dung"},
    {"customer_id": 5, "customer_name": "Hoang Van Huy"},
    {"customer_id": 6, "customer_name": "Phan Thi Khanh"},
    {"customer_id": 7, "customer_name": "Vu Van Linh"},
    {"customer_id": 8, "customer_name": "Dang Thi Minh"},
    {"customer_id": 9, "customer_name": "Bui Van Nam"},
    {"customer_id": 10, "customer_name": "Do Thi Phuong"},
    {"customer_id": 11, "customer_name": "Nguyen Van Quang"},
    {"customer_id": 12, "customer_name": "Tran Thi Son"},
    {"customer_id": 13, "customer_name": "Le Van Trang"},
    {"customer_id": 14, "customer_name": "Pham Thi Tuan"},
    {"customer_id": 15, "customer_name": "Hoang Van Vy"},
    {"customer_id": 16, "customer_name": "Phan Thi Yen"},
    {"customer_id": 17, "customer_name": "Vu Van Duc"},
    {"customer_id": 18, "customer_name": "Dang Thi Hoa"},
    {"customer_id": 19, "customer_name": "Bui Van Long"},
    {"customer_id": 20, "customer_name": "Do Thi Mai"},
    {"customer_id": 21, "customer_name": "Nguyen Van Hung"},
    {"customer_id": 22, "customer_name": "Tran Thi Lan"},
    {"customer_id": 23, "customer_name": "Le Van Thanh"},
    {"customer_id": 24, "customer_name": "Pham Thi Huong"},
    {"customer_id": 25, "customer_name": "Hoang Van Dat"},
    {"customer_id": 26, "customer_name": "Phan Thi Ngoc"},
    {"customer_id": 27, "customer_name": "Vu Van Tai"},
    {"customer_id": 28, "customer_name": "Dang Thi Oanh"},
    {"customer_id": 29, "customer_name": "Bui Van Khoa"},
    {"customer_id": 30, "customer_name": "Do Thi Thao"},
]

ADDRESSES = [
    "12 Nguyen Trai, Thanh Xuan, Ha Noi",
    "45 Le Loi, District 1, Ho Chi Minh",
    "78 Tran Phu, Hai Chau, Da Nang",
    "23 Lach Tray, Ngo Quyen, Hai Phong",
    "9 Ninh Kieu, Ninh Kieu, Can Tho",
    "101 Tran Phu, Nha Trang, Khanh Hoa",
    "56 Hung Vuong, Hue, Thua Thien Hue",
    "88 Ha Long, Ha Long, Quang Ninh",
    "15 Ly Thai To, Bac Ninh, Bac Ninh",
    "90 Ba Cu, Vung Tau, Ba Ria Vung Tau",
    "11 Cach Mang Thang Tam, Thu Dau Mot, Binh Duong",
    "73 Pham Van Thuan, Bien Hoa, Dong Nai",
    "35 Phan Chau Trinh, Hoi An, Quang Nam"
]

def random_customer():
    return random.choice(CUSTOMERS)

def random_address():
    return random.choice(ADDRESSES)

def random_quantity():
    return random.randint(1, 5)

def random_time():
    now = datetime.now()
    delta = timedelta(minutes=random.randint(0, 10))
    return now - delta

def random_order_status():
    return random.choice(ORDER_STATUSES)

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def generate_orders():
    conn = get_connection()
    cur = conn.cursor()

    try:
        num_orders = random.randint(2, 5)

        for _ in range(num_orders):
            customer = random_customer()
            address = random_address()
            created_at = random_time()
            order_status = random_order_status()

            cur.execute("""
                INSERT INTO source.orders (
                    customer_id,
                    customer_name,
                    address,
                    created_at,
                    order_status
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING order_id
            """, (
                customer["customer_id"],
                customer["customer_name"],
                address,
                created_at,
                order_status
            ))

            order_id = cur.fetchone()[0]

            num_lines = random.randint(1, 4)
            selected_products = random.sample(PRODUCTS, k=min(num_lines, len(PRODUCTS)))

            for product_name, base_price in selected_products:
                variation = random.randint(-200000, 200000)
                unit_price = max(50000, base_price + variation)
                quantity = random_quantity()

                cur.execute("""
                    INSERT INTO source.order_lines (
                        order_id,
                        product_name,
                        quantity,
                        unit_price
                    )
                    VALUES (%s, %s, %s, %s)
                """, (
                    order_id,
                    product_name,
                    quantity,
                    unit_price
                ))

        conn.commit()
        print(f"✔ Sinh {num_orders} đơn hàng mới")

    except Exception as e:
        conn.rollback()
        print("❌ Lỗi generator:", e)

    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    while True:
        generate_orders()
        time.sleep(30)