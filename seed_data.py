
import requests

AUTH_URL = "http://localhost:9001/auth"

# Test-only password for generated dummy accounts
SEED_PASSWORD = "OmniStock@123"

users = []

for i in range(1, 31):
    users.append({
        "username": f"seed_user{i:02d}",
        "password": SEED_PASSWORD,
        "role": "ADMIN" if i <= 2 else "USER"
    })

print("\nCreating dummy users...\n")

for user in users:
    try:
        response = requests.post(
            f"{AUTH_URL}/register",
            json=user,
            timeout=10
        )

        if response.ok:
            print(f"Created: {user['username']}")
        else:
            print(
                f"Skipped/Failed: {user['username']} "
                f"| HTTP {response.status_code} | {response.text}"
            )

    except requests.RequestException as error:
        print(f"Error for {user['username']}: {error}")

print("\nLogging in with seed_user01...")

login_response = requests.post(
    f"{AUTH_URL}/login",
    json={
        "username": "seed_user01",
        "password": SEED_PASSWORD
    },
    timeout=10
)

if login_response.ok:
    token = login_response.json()["token"]
    print("Login successful. JWT token obtained.")
else:
    print("Login failed:", login_response.status_code)
    print(login_response.text)
    raise SystemExit("Cannot continue without a JWT token.")


# ---------------------------------
# PRODUCT SERVICE - CREATE PRODUCTS
# ---------------------------------

GATEWAY_URL = "http://localhost:8080"

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

products = [
    ("Raspberry Pi 5", "RPI-001", "Computing", 6500),
    ("Arduino Uno R3", "ARD-002", "Development Boards", 750),
    ("ESP32 Development Board", "ESP-003", "IoT", 450),
    ("Ultrasonic Sensor", "SEN-004", "Sensors", 120),
    ("DHT11 Temperature Sensor", "SEN-005", "Sensors", 90),
    ("Servo Motor SG90", "MOT-006", "Motors", 180),
    ("DC Gear Motor", "MOT-007", "Motors", 250),
    ("Relay Module 5V", "REL-008", "Electronics", 110),
    ("Breadboard 830 Points", "BRD-009", "Prototyping", 150),
    ("Jumper Wire Kit", "WIR-010", "Accessories", 100),
    ("Lithium Battery 18650", "BAT-011", "Power", 220),
    ("OLED Display 0.96", "DSP-012", "Displays", 280),
    ("LCD Display 16x2", "DSP-013", "Displays", 180),
    ("PIR Motion Sensor", "SEN-014", "Sensors", 130),
    ("IR Sensor Module", "SEN-015", "Sensors", 70),
    ("NodeMCU ESP8266", "ESP-016", "IoT", 320),
    ("Arduino Nano", "ARD-017", "Development Boards", 400),
    ("L298N Motor Driver", "DRV-018", "Motor Drivers", 180),
    ("USB Type C Cable", "CAB-019", "Accessories", 120),
    ("5V Power Adapter", "PWR-020", "Power", 250),
    ("Micro SD Card 32GB", "MEM-021", "Storage", 450),
    ("Raspberry Pi Camera", "CAM-022", "Cameras", 1800),
    ("RFID Reader Module", "RFID-023", "IoT", 160),
    ("Fingerprint Sensor", "BIO-024", "Biometrics", 850),
    ("Gas Sensor MQ2", "SEN-025", "Sensors", 170),
    ("LED Assortment Kit", "LED-026", "Components", 140),
    ("Capacitor Kit", "CAP-027", "Components", 200),
    ("Resistor Kit", "RES-028", "Components", 180),
    ("Buzzer Module", "BUZ-029", "Electronics", 60),
    ("Stepper Motor", "MOT-030", "Motors", 550)
]

print("\nCreating products...\n")

# Read existing products to avoid duplicate SKUs
existing_response = requests.get(
    f"{GATEWAY_URL}/api/products",
    headers=headers,
    timeout=10
)

if not existing_response.ok:
    raise SystemExit(
        f"Could not read products: {existing_response.status_code} "
        f"{existing_response.text}"
    )

existing_products = existing_response.json()
existing_skus = {
    product["sku"] for product in existing_products
}

product_ids = {}

for name, sku, category, price in products:
    if sku in existing_skus:
        print(f"Already exists: {sku}")
        continue

    product_data = {
        "name": name,
        "sku": sku,
        "category": category,
        "price": price
    }

    response = requests.post(
        f"{GATEWAY_URL}/api/products",
        json=product_data,
        headers=headers,
        timeout=10
    )

    if response.ok:
        saved_product = response.json()
        product_ids[sku] = saved_product["id"]
        print(f"Created: {name} | ID: {saved_product['id']}")
    else:
        print(f"Failed: {sku} | {response.status_code} | {response.text}")

print("\nProduct creation section completed.")

# Retrieve IDs of all products, including existing ones

all_products_response = requests.get(
    f"{GATEWAY_URL}/api/products",
    headers=headers,
    timeout=10
)

if not all_products_response.ok:
    raise SystemExit("Could not retrieve product IDs.")

target_skus = {sku for _, sku, _, _ in products}

product_ids = {
    p["sku"]: p["id"]
    for p in all_products_response.json()
    if p["sku"] in target_skus
}

print(f"\nTotal available seed products: {len(product_ids)}")

# ---------------------------------
# INVENTORY SERVICE - CREATE STOCK
# ---------------------------------

INVENTORY_URL = f"{GATEWAY_URL}/api/inventory"

warehouses = ["HYD-01", "VJA-01", "BLR-01"]

print("\nCreating inventory records...\n")

# Get existing inventory to avoid duplicate records
stock_response = requests.get(
    INVENTORY_URL,
    headers=headers,
    timeout=10
)

if not stock_response.ok:
    raise SystemExit(
        f"Could not retrieve inventory: {stock_response.status_code} "
        f"{stock_response.text}"
    )

existing_stock = stock_response.json()

existing_stock_keys = {
    (item["productId"], item["warehouseCode"])
    for item in existing_stock
}

quantities = [
    5, 8, 12, 25, 40, 60, 15, 7, 30, 50,
    18, 35, 9, 45, 20, 55, 6, 28, 70, 14,
    32, 10, 48, 22, 65, 11, 38, 16, 80, 26
]

created_stock = 0

for index, (name, sku, category, price) in enumerate(products):

    product_id = product_ids.get(sku)

    if product_id is None:
        print(f"Skipped {sku}: Product ID not found")
        continue

    warehouse = warehouses[index % len(warehouses)]
    quantity = quantities[index]

    stock_key = (product_id, warehouse)

    if stock_key in existing_stock_keys:
        print(f"Already exists: {sku} at {warehouse}")
        continue

    stock_data = {
        "productId": product_id,
        "warehouseCode": warehouse,
        "quantity": quantity
    }

    response = requests.post(
        INVENTORY_URL,
        json=stock_data,
        headers=headers,
        timeout=10
    )

    if response.ok:
        created_stock += 1
        existing_stock_keys.add(stock_key)
        print(
            f"Created stock: {name} | "
            f"{warehouse} | Quantity: {quantity}"
        )
    else:
        print(
            f"Failed: {sku} | "
            f"HTTP {response.status_code} | {response.text}"
        )

print(f"\nNew inventory records created: {created_stock}")

# ---------------------------------
# ORDER SERVICE - CREATE ORDERS
# ---------------------------------

ORDER_URL = f"{GATEWAY_URL}/api/orders"

print("\nCreating customer orders...\n")

# Retrieve existing orders to avoid duplicate seed orders
orders_response = requests.get(
    ORDER_URL,
    headers=headers,
    timeout=10
)

if not orders_response.ok:
    raise SystemExit(
        f"Could not retrieve orders: {orders_response.status_code} "
        f"{orders_response.text}"
    )

existing_orders = orders_response.json()

existing_order_keys = {
    (order["productId"], order["warehouseCode"], order["quantity"])
    for order in existing_orders
}

# Retrieve current stock before placing orders
stock_response = requests.get(
    INVENTORY_URL,
    headers=headers,
    timeout=10
)

if not stock_response.ok:
    raise SystemExit("Could not retrieve stock before creating orders.")

current_stock = {
    (item["productId"], item["warehouseCode"]): item["quantity"]
    for item in stock_response.json()
}

created_orders = 0

for index, (name, sku, category, price) in enumerate(products):

    product_id = product_ids.get(sku)

    if product_id is None:
        print(f"Skipped {sku}: Product ID not found")
        continue

    warehouse = warehouses[index % len(warehouses)]
    quantity = 1

    order_key = (product_id, warehouse, quantity)
    available_quantity = current_stock.get((product_id, warehouse), 0)

    if order_key in existing_order_keys:
        print(f"Already ordered: {sku} at {warehouse}")
        continue

    if available_quantity < quantity:
        print(f"Skipped {sku}: Insufficient stock at {warehouse}")
        continue

    order_data = {
        "productId": product_id,
        "warehouseCode": warehouse,
        "quantity": quantity
    }

    response = requests.post(
        ORDER_URL,
        json=order_data,
        headers=headers,
        timeout=15
    )

    if response.status_code in (200, 201):
        created_orders += 1
        existing_order_keys.add(order_key)
        current_stock[(product_id, warehouse)] -= quantity

        print(
            f"Order created: {sku} | "
            f"Warehouse: {warehouse} | Quantity: {quantity}"
        )
    else:
        print(
            f"Order failed: {sku} | "
            f"HTTP {response.status_code} | {response.text}"
        )

print(f"\nNew orders created: {created_orders}")
print("\nOmniStock data seeding completed!")

