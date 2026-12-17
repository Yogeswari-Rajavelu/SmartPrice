from database import get_db_connection

try:
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO products (product_name, category) VALUES (%s, %s)",
        ("Samsung Galaxy S24", "Electronics")
    )

    connection.commit()

    print("Product inserted successfully!")

    cursor.close()
    connection.close()

except Exception as e:
    print("Error:", e)