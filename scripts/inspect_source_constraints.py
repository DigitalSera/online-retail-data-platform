from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            'addresses.address_id' AS key_column,
            COUNT(*) AS total_rows,
            COUNT(DISTINCT address_id) AS unique_values,
            COUNT(*) - COUNT(DISTINCT address_id) AS duplicates_or_nulls
        FROM shop.addresses

        UNION ALL

        SELECT
            'categories.category_id',
            COUNT(*),
            COUNT(DISTINCT category_id),
            COUNT(*) - COUNT(DISTINCT category_id)
        FROM shop.categories

        UNION ALL

        SELECT
            'customers.customer_id',
            COUNT(*),
            COUNT(DISTINCT customer_id),
            COUNT(*) - COUNT(DISTINCT customer_id)
        FROM shop.customers

        UNION ALL

        SELECT
            'order_items.order_item_id',
            COUNT(*),
            COUNT(DISTINCT order_item_id),
            COUNT(*) - COUNT(DISTINCT order_item_id)
        FROM shop.order_items

        UNION ALL

        SELECT
            'orders.order_id',
            COUNT(*),
            COUNT(DISTINCT order_id),
            COUNT(*) - COUNT(DISTINCT order_id)
        FROM shop.orders

        UNION ALL

        SELECT
            'payments.payment_id',
            COUNT(*),
            COUNT(DISTINCT payment_id),
            COUNT(*) - COUNT(DISTINCT payment_id)
        FROM shop.payments

        UNION ALL

        SELECT
            'products.product_id',
            COUNT(*),
            COUNT(DISTINCT product_id),
            COUNT(*) - COUNT(DISTINCT product_id)
        FROM shop.products;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    print("\nCANDIDATE PRIMARY KEY VALIDATION")
    print("=" * 85)
    print(
        f"{'KEY COLUMN':<30}"
        f"{'TOTAL ROWS':<15}"
        f"{'UNIQUE VALUES':<18}"
        f"{'DUPLICATES/NULLS':<20}"
    )
    print("-" * 85)

    for row in results:
        print(
            f"{row[0]:<30}"
            f"{row[1]:<15}"
            f"{row[2]:<18}"
            f"{row[3]:<20}"
        )

    print("\nValidation completed.")

    cursor.close()
    connection.close()

except Exception as error:
    print("Primary key validation failed:", error)