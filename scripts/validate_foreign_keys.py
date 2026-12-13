from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    checks = [
        (
            "orders.customer_id -> customers.customer_id",
            """
            SELECT COUNT(*)
            FROM shop.orders o
            LEFT JOIN shop.customers c
                ON o.customer_id = c.customer_id
            WHERE c.customer_id IS NULL;
            """
        ),
        (
            "orders.shipping_address_id -> addresses.address_id",
            """
            SELECT COUNT(*)
            FROM shop.orders o
            LEFT JOIN shop.addresses a
                ON o.shipping_address_id = a.address_id
            WHERE o.shipping_address_id IS NOT NULL
              AND a.address_id IS NULL;
            """
        ),
        (
            "order_items.order_id -> orders.order_id",
            """
            SELECT COUNT(*)
            FROM shop.order_items oi
            LEFT JOIN shop.orders o
                ON oi.order_id = o.order_id
            WHERE o.order_id IS NULL;
            """
        ),
        (
            "order_items.product_id -> products.product_id",
            """
            SELECT COUNT(*)
            FROM shop.order_items oi
            LEFT JOIN shop.products p
                ON oi.product_id = p.product_id
            WHERE p.product_id IS NULL;
            """
        ),
        (
            "products.category_id -> categories.category_id",
            """
            SELECT COUNT(*)
            FROM shop.products p
            LEFT JOIN shop.categories c
                ON p.category_id = c.category_id
            WHERE c.category_id IS NULL;
            """
        ),
        (
            "payments.order_id -> orders.order_id",
            """
            SELECT COUNT(*)
            FROM shop.payments p
            LEFT JOIN shop.orders o
                ON p.order_id = o.order_id
            WHERE o.order_id IS NULL;
            """
        ),
        (
            "addresses.customer_id -> customers.customer_id",
            """
            SELECT COUNT(*)
            FROM shop.addresses a
            LEFT JOIN shop.customers c
                ON a.customer_id = c.customer_id
            WHERE c.customer_id IS NULL;
            """
        )
    ]

    print("\nFOREIGN KEY RELATIONSHIP VALIDATION")
    print("=" * 85)

    for relationship, query in checks:
        cursor.execute(query)
        orphan_count = cursor.fetchone()[0]

        status = "PASS" if orphan_count == 0 else "CHECK REQUIRED"

        print(f"{relationship}")
        print(f"Orphan records: {orphan_count} | Status: {status}")
        print("-" * 85)

    cursor.close()
    connection.close()

except Exception as error:
    print("Foreign key validation failed:", error)