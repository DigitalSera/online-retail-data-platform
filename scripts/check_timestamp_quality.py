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

    cursor.execute("SELECT CURRENT_TIMESTAMP;")
    database_time = cursor.fetchone()[0]

    print("\nTIMESTAMP DATA QUALITY CHECK")
    print("=" * 85)
    print("Database current time:", database_time)
    print("=" * 85)

    for table in tables:

        query = f"""
            SELECT
                COUNT(*) AS total_records,

                COUNT(*) FILTER (
                    WHERE created_at > CURRENT_TIMESTAMP
                ) AS future_created_records,

                COUNT(*) FILTER (
                    WHERE updated_at > CURRENT_TIMESTAMP
                ) AS future_updated_records,

                COUNT(*) FILTER (
                    WHERE updated_at < created_at
                ) AS updated_before_created,

                COUNT(*) FILTER (
                    WHERE updated_at > created_at
                ) AS records_updated_after_creation

            FROM shop.{table};
        """

        cursor.execute(query)
        result = cursor.fetchone()

        print(f"\nTABLE: {table}")
        print(f"Total records: {result[0]}")
        print(f"Future creation timestamps: {result[1]}")
        print(f"Future update timestamps: {result[2]}")
        print(f"Updated before creation: {result[3]}")
        print(f"Updated after creation: {result[4]}")
        print("-" * 85)

    cursor.close()
    connection.close()

except Exception as error:
    print("Timestamp quality check failed:", error)