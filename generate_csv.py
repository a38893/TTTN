import csv
import random
from datetime import datetime, timedelta

# =========================
# CONFIG
# =========================

NUM_ORDERS = 30   # số đơn hàng

OUTPUT_ORDERS = "orders.csv"
OUTPUT_LINES = "order_lines.csv"

# =========================
# DATA
# =========================

CUSTOMERS = [
    (101, "Nguyen Van An"),
    (102, "Tran Thi Binh"),
    (103, "Le Van Chi"),
    (104, "Pham Thi Dung"),
    (105, "Hoang Van Huy"),
    (106, "Phan Thi Khanh"),
    (107, "Vu Van Linh"),
    (108, "Dang Thi Minh"),
    (109, "Bui Van Nam"),
    (110, "Do Thi Phuong")
]

ADDRESSES = [
    "12 Nguyen Trai, Thanh Xuan, Ha Noi",
    "45 Le Loi, District 1, Ho Chi Minh",
    "78 Tran Phu, Hai Chau, Da Nang",
    "23 Lach Tray, Ngo Quyen, Hai Phong",
    "9 Ninh Kieu, Can Tho",
    "101 Tran Phu, Nha Trang",
    "56 Hung Vuong, Hue",
    "88 Ha Long, Quang Ninh",
    "15 Ly Thai To, Bac Ninh",
    "67 Quang Trung, Nghe An"
]

PRODUCTS = [
    (9001, "Laptop Gaming", "Electronics", "LT-GM-01", 15000000),
    (9002, "Wireless Mouse", "Accessories", "MS-WL-02", 250000),
    (9003, "Keyboard", "Accessories", "KB-03", 600000),
    (9004, "Monitor", "Electronics", "MN-04", 3500000),
    (9005, "Headphone", "Accessories", "HP-05", 1200000),
    (9006, "Smartphone", "Electronics", "PH-06", 12000000),
    (9007, "Tablet", "Electronics", "TB-07", 8000000),
    (9008, "Camera", "Electronics", "CM-08", 10000000),
    (9009, "Speaker", "Electronics", "SP-09", 2000000),
    (9010, "Smartwatch", "Accessories", "SW-10", 5000000)
]

STATUSES = ["PENDING", "CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"]
PAYMENTS = ["COD", "Bank Transfer", "E-Wallet"]
PLATFORMS = ["Shopee", "TikTok Shop"]

# =========================
# RANDOM FUNCTIONS
# =========================

def random_time():
    now = datetime.now()
    return now - timedelta(minutes=random.randint(0, 500))

def random_phone():
    return "09" + "".join([str(random.randint(0, 9)) for _ in range(8)])

# =========================
# GENERATE CSV
# =========================

def generate_csv():
    order_id_start = 5000
    order_line_id = 1

    orders_data = []
    lines_data = []

    for i in range(NUM_ORDERS):
        order_id = order_id_start + i

        customer_id, customer_name = random.choice(CUSTOMERS)
        address = random.choice(ADDRESSES)

        order_status = random.choice(STATUSES)
        payment_method = random.choice(PAYMENTS)
        platform = random.choice(PLATFORMS)

        shipping_fee = random.randint(20000, 40000)
        voucher_amount = random.choice([0, 10000, 20000, 50000])

        created_at = random_time()

        # ===== orders.csv =====
        orders_data.append([
            order_id,
            customer_id,
            customer_name,
            random_phone(),
            address,
            order_status,
            payment_method,
            shipping_fee,
            voucher_amount,
            created_at.strftime("%Y-%m-%d %H:%M:%S"),
            platform
        ])

        # ===== order_lines.csv =====
        num_lines = random.randint(1, 4)
        selected_products = random.sample(PRODUCTS, k=num_lines)

        for prod in selected_products:
            product_id, product_name, category, sku, base_price = prod

            quantity = random.randint(1, 3)
            discount = random.choice([0, 5000, 10000, 20000])

            unit_price = base_price + random.randint(-100000, 100000)

            lines_data.append([
                order_line_id,
                order_id,
                product_id,
                product_name,
                category,
                sku,
                quantity,
                unit_price,
                discount
            ])

            order_line_id += 1

    # =========================
    # WRITE FILES
    # =========================

    with open(OUTPUT_ORDERS, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "order_id", "customer_id", "customer_name", "phone_number",
            "full_address", "order_status", "payment_method",
            "shipping_fee", "voucher_amount", "order_created_at", "platform"
        ])
        writer.writerows(orders_data)

    with open(OUTPUT_LINES, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "order_line_id", "order_id", "product_id",
            "product_name", "category_name", "seller_sku",
            "quantity", "unit_price", "discount_amount"
        ])
        writer.writerows(lines_data)

    print(f"✔ Generated {OUTPUT_ORDERS} ({len(orders_data)} rows)")
    print(f"✔ Generated {OUTPUT_LINES} ({len(lines_data)} rows)")

# =========================

if __name__ == "__main__":
    generate_csv()