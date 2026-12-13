from source_connection import get_source_connection

try:
    connection = get_source_connection()
    cursor = connection.cursor()

    query = """
        SELECT
            event_object_table,
            trigger_name,
            action_timing,
            event_manipulation,
            action_statement
        FROM information_schema.triggers
        WHERE trigger_schema = 'shop'
        ORDER BY event_object_table, trigger_name;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    print("\nSOURCE DATABASE TRIGGERS")
    print("=" * 100)

    if results:
        for row in results:
            print(f"""
Table:       {row[0]}
Trigger:     {row[1]}
Timing:      {row[2]}
Event:       {row[3]}
Action:      {row[4]}
--------------------------------------------
""")
    else:
        print("No visible triggers found in the shop schema.")

    print("Total triggers found:", len(results))

    cursor.close()
    connection.close()

except Exception as error:
    print("Trigger inspection failed:", error)
    