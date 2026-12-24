
from decimal import Decimal
from random import Random

from faker import Faker
from sqlalchemy import select, func

from database.connection import SessionLocal

from database.models import (
    Customer,
    Product,
    Order,
    OrderItem,
    RefundRequest,
)


# Reproducible fake data
fake = Faker("en_US")
fake.seed_instance(42)

rng = Random(42)


# =========================
# Product Catalog
# =========================

PRODUCT_CATALOG = [
    ("LAP-001", "Dell Inspiron 15 Laptop", 32000, 4),
    ("LAP-002", "HP Pavilion 14 Laptop", 28500, 0),
    ("MOU-001", "Logitech M185 Wireless Mouse", 550, 15),
    ("CHR-001", "Anker 30W USB-C Charger", 1200, 8),
    ("SSD-001", "Samsung T7 Portable SSD 1TB", 4500, 3),
    ("LAP-003", "Lenovo IdeaPad Slim 3 Laptop", 27000, 35),
    ("LAP-004", "ASUS VivoBook 15 Laptop", 31000, 30),
    ("KEY-001", "Logitech K380 Bluetooth Keyboard", 1800, 40),
    ("KEY-002", "Redragon K552 Mechanical Keyboard", 2200, 25),
    ("HDP-001", "Sony WH-CH520 Wireless Headphones", 2600, 30),
    ("HDP-002", "JBL Tune 510BT Headphones", 1900, 35),
    ("EAR-001", "Samsung Galaxy Buds FE", 4200, 20),
    ("PWB-001", "Anker PowerCore 20000 Power Bank", 2600, 30),
    ("CHR-002", "Baseus 20W USB-C Charger", 850, 45),
    ("HUB-001", "UGREEN USB-C Hub 6-in-1", 1900, 25),
    ("SDC-001", "SanDisk Ultra microSD 256GB", 1100, 40),
    ("HDD-001", "WD Elements External HDD 2TB", 3900, 20),
    ("EAR-002", "Xiaomi Redmi Buds 5", 2200, 25),
    ("CAM-001", "Logitech C920 HD Webcam", 4200, 15),
    ("RTR-001", "TP-Link Archer C6 Wi-Fi Router", 2100, 20),
]


def seed_customers(session):

    customers = []

    for i in range(1, 51):

        email = f"customer{i:03d}@example.com"

        customer = session.scalar(
            select(Customer).where(Customer.email == email)
        )

        if customer is None:

            customer = Customer(
                name=fake.name(),
                email=email,
                phone=fake.phone_number()[:30],
            )

            session.add(customer)

        customers.append(customer)

    session.flush()

    print(f"Customers ready: {len(customers)}")

    return customers


def seed_products(session):

    products = []

    for sku, name, price, stock in PRODUCT_CATALOG:

        product = session.scalar(
            select(Product).where(Product.sku == sku)
        )

        if product is None:

            product = Product(
                sku=sku,
                name=name,
                description=f"{name} - Electronics store product",
                price=Decimal(str(price)),
                stock=stock,
                is_active=True,
            )

            session.add(product)

        products.append(product)

    session.flush()

    print(f"Products ready: {len(products)}")

    return products


def seed_orders(session, customers, products):

    created_orders = 0
    created_refunds = 0

    order_statuses = [
        "pending",
        "processing",
        "shipped",
        "delivered",
        "cancelled",
    ]

    status_weights = [10, 15, 25, 40, 10]

    refund_reasons = [
        "Received a damaged product",
        "Product does not match the description",
        "Received the wrong item",
        "Product stopped working",
    ]

    for i in range(1, 101):

        order_number = f"SSA-2026-{i:05d}"

        existing_order = session.scalar(
            select(Order).where(
                Order.order_number == order_number
            )
        )

        # Avoid duplicate orders when running the script again
        if existing_order is not None:
            continue

        available_products = [
            product for product in products
            if product.is_active and product.stock > 0
        ]

        if not available_products:
            print("No products with available stock!")
            break

        customer = rng.choice(customers)

        number_of_items = rng.randint(
            1,
            min(3, len(available_products))
        )

        selected_products = rng.sample(
            available_products,
            number_of_items
        )

        order_items = []
        total = Decimal("0.00")

        for product in selected_products:

            quantity = rng.randint(
                1,
                min(2, product.stock)
            )

            unit_price = Decimal(str(product.price))

            item = OrderItem(
                product=product,
                quantity=quantity,
                unit_price=unit_price,
            )

            order_items.append(item)

            total += unit_price * quantity

            # Reduce available stock
            product.stock -= quantity

        status = rng.choices(
            order_statuses,
            weights=status_weights,
            k=1
        )[0]

        order = Order(
            order_number=order_number,
            customer=customer,
            status=status,
            total=total,
            shipping_address=fake.address().replace("\n", ", "),
            items=order_items,
        )

        session.add(order)
        session.flush()

        created_orders += 1

        # Create occasional refund requests
        if status == "delivered" and rng.random() < 0.15:

            refund = RefundRequest(
                order=order,
                reason=rng.choice(refund_reasons),
                status="pending",
                requested_amount=total,
            )

            session.add(refund)

            created_refunds += 1

    print(f"New Orders created: {created_orders}")
    print(f"New Refund Requests created: {created_refunds}")


def seed_database():

    print("\nStarting database seeding...\n")

    # The transaction commits automatically on success
    # and rolls back if an exception occurs.
    with SessionLocal.begin() as session:

        customers = seed_customers(session)

        products = seed_products(session)

        seed_orders(
            session,
            customers,
            products
        )

        customer_count = session.scalar(
            select(func.count()).select_from(Customer)
        )

        product_count = session.scalar(
            select(func.count()).select_from(Product)
        )

        order_count = session.scalar(
            select(func.count()).select_from(Order)
        )

        item_count = session.scalar(
            select(func.count()).select_from(OrderItem)
        )

        refund_count = session.scalar(
            select(func.count()).select_from(RefundRequest)
        )

        print("\nDatabase Summary:")
        print(f"Customers: {customer_count}")
        print(f"Products: {product_count}")
        print(f"Orders: {order_count}")
        print(f"Order Items: {item_count}")
        print(f"Refund Requests: {refund_count}")


if __name__ == "__main__":
    seed_database()
