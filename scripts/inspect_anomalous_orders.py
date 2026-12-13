from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            o.order_id,
            o.order_date,
            o.created_at,
            o.updated_at,
            COUNT(oi.order_item_id) AS order_item_count,
            MIN(oi.created_at) AS earliest_item_created,
            MAX(oi.created_at) AS latest_item_created
        FROM shop.orders o
        INNER JOIN shop.order_items oi
            ON o.order_id = oi.order_id
        WHERE oi.created_at > CURRENT_TIMESTAMP
        GROUP BY
            o.order_id,
            o.order_date,
            o.created_at,
            o.updated_at
        ORDER BY o.order_id;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    print("\nANOMALOUS ORDER INVESTIGATION")
    print("=" * 100)

    for row in results:
        print(f"""
Order ID:              {row[0]}
Order Date:            {row[1]}
Order Created:         {row[2]}
Order Updated:         {row[3]}
Number of Order Items: {row[4]}
Earliest Item Created: {row[5]}
Latest Item Created:   {row[6]}
------------------------------------------------------------
""")

    print("Total affected orders:", len(results))

    cursor.close()
    connection.close()

except Exception as error:
    print("Order investigation failed:", error)