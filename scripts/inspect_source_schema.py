from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'shop'
        ORDER BY table_name, ordinal_position;
    """

    cursor.execute(query)

    columns = cursor.fetchall()

    print("\nSOURCE DATABASE SCHEMA")
    print("=" * 70)

    for column in columns:
        print(
            f"Table: {column[0]} | "
            f"Column: {column[1]} | "
            f"Data Type: {column[2]} | "
            f"Nullable: {column[3]}"
        )

    print("\nTotal columns inspected:", len(columns))

    cursor.close()
    connection.close()

except Exception as error:
    print("Schema inspection failed:", error)