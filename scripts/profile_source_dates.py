from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    tables = [
        "addresses",
        "categories",
        "customers",
        "order_items",
        "orders",
        "payments",
        "products"
    ]

    print("\nSOURCE TABLE DATE PROFILING")
    print("=" * 100)

    for table in tables:

        query = f"""
            SELECT
                MIN(created_at),
                MAX(created_at),
                MIN(updated_at),
                MAX(updated_at)
            FROM shop.{table};
        """

        cursor.execute(query)
        result = cursor.fetchone()

        print(f"\nTABLE: {table}")
        print(f"Earliest created: {result[0]}")
        print(f"Latest created:   {result[1]}")
        print(f"Earliest updated: {result[2]}")
        print(f"Latest updated:   {result[3]}")
        print("-" * 70)

    cursor.close()
    connection.close()

except Exception as error:
    print("Date profiling failed:", error)