from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            order_item_id,
            order_id,
            product_id,
            created_at,
            updated_at
        FROM shop.order_items
        WHERE created_at > CURRENT_TIMESTAMP
           OR updated_at > CURRENT_TIMESTAMP
        ORDER BY created_at;
    """

    cursor.execute(query)
    records = cursor.fetchall()

    print("\nFUTURE-DATED ORDER ITEMS")
    print("=" * 100)

    for record in records:
        print(f"""
Order Item ID: {record[0]}
Order ID:      {record[1]}
Product ID:    {record[2]}
Created At:    {record[3]}
Updated At:    {record[4]}
----------------------------------------
""")

    print("Total future-dated records:", len(records))

    cursor.close()
    connection.close()

except Exception as error:
    print("Inspection failed:", error)