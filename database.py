import os
import math
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    required = ["DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME"]
    missing = [key for key in required if os.getenv(key) is None]
    if missing:
        raise RuntimeError("Missing database settings in .env: " + ", ".join(missing))
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def safe_number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def save_products(products):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        for product in products:
            name = product.get("name")
            seller = product.get("seller")
            price = safe_number(product.get("price"))
            if not name or not seller or price is None or price <= 0:
                continue

            delivery = safe_number(product.get("delivery_charge"))
            if delivery is not None and delivery < 0:
                delivery = None

            cursor.execute(
                "SELECT id FROM products WHERE product_name = %s LIMIT 1",
                (name,),
            )
            row = cursor.fetchone()
            if row:
                product_id = row[0]
                cursor.execute(
                    "UPDATE products SET category = %s WHERE id = %s",
                    (product.get("category", "Uncategorized"), product_id),
                )
            else:
                cursor.execute(
                    "INSERT INTO products (product_name, category) VALUES (%s, %s)",
                    (name, product.get("category", "Uncategorized")),
                )
                product_id = cursor.lastrowid

            cursor.execute(
                "SELECT id FROM seller_offers WHERE product_id = %s AND seller_name = %s LIMIT 1",
                (product_id, seller),
            )
            offer = cursor.fetchone()
            if offer:
                cursor.execute(
                    "UPDATE seller_offers SET price = %s, delivery_charge = %s WHERE id = %s",
                    (price, delivery, offer[0]),
                )
            else:
                cursor.execute(
                    "INSERT INTO seller_offers (product_id, seller_name, price, delivery_charge) VALUES (%s, %s, %s, %s)",
                    (product_id, seller, price, delivery),
                )
        connection.commit()
        print("Products saved successfully.")
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def save_price_history(products):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        for product in products:
            name = product.get("name")
            seller = product.get("seller")
            price = safe_number(product.get("price"))
            if not name or not seller or price is None or price <= 0:
                continue

            delivery = safe_number(product.get("delivery_charge"))
            quality = safe_number(product.get("quality_score"))
            # Existing schema calls this column total_cost. It stores the
            # comparable amount; the history page explains when delivery is unknown.
            compared_amount = safe_number(product.get("comparison_price"))
            if compared_amount is None:
                compared_amount = price

            cursor.execute(
                """INSERT INTO price_history
                (product_name, seller_name, price, delivery_charge, total_cost, quality_score)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (name, seller, price, delivery, compared_amount, quality),
            )
        connection.commit()
        print("Price history saved successfully.")
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def get_price_history(product_name):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """SELECT product_name, seller_name, price, delivery_charge,
                      total_cost, quality_score, recorded_at
               FROM price_history
               WHERE product_name LIKE %s
               ORDER BY recorded_at ASC, id ASC""",
            (f"%{product_name}%",),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()
