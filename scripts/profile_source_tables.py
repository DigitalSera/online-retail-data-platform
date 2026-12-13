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

    print("\nSOURCE TABLE ROW COUNTS")
    print("=" * 60)

    total_records = 0

    for table in tables:
        query = f"SELECT COUNT(*) FROM shop.{table};"

        cursor.execute(query)
        row_count = cursor.fetchone()[0]

        total_records += row_count

        print(f"{table:<20} {row_count:>15,} rows")

    print("-" * 60)
    print(f"{'TOTAL RECORDS':<20} {total_records:>15,}")

    cursor.close()
    connection.close()

except Exception as error:
    print("Source profiling failed:", error)