from source_connection import get_source_connection
from db_connection import get_warehouse_connection

TABLES = [
    "addresses",
    "categories",
    "customers",
    "order_items",
    "orders",
    "payments",
    "products"
]


def main():

    source_conn = None
    warehouse_conn = None

    try:
        print("\nINITIALIZING ETL WATERMARKS")
        print("=" * 60)

        # Connect to source database
        source_conn = get_source_connection()
        source_cursor = source_conn.cursor()

        # Capture the source database timestamp
        source_cursor.execute("SELECT CURRENT_TIMESTAMP")
        source_timestamp = source_cursor.fetchone()[0]

        # Connect to warehouse
        warehouse_conn = get_warehouse_connection()
        warehouse_cursor = warehouse_conn.cursor()

        # Initialize one watermark per table
        for table in TABLES:

            warehouse_cursor.execute(
                """
                INSERT INTO staging.etl_watermarks
                (
                    table_name,
                    last_updated_at,
                    last_extracted_at,
                    rows_extracted
                )
                VALUES (%s, %s, CURRENT_TIMESTAMP, 0)

                ON CONFLICT (table_name) DO NOTHING;
                """,
                (table, source_timestamp)
            )

            print(f"Initialized watermark: {table}")

        warehouse_conn.commit()

        print("\n" + "=" * 60)
        print("WATERMARK INITIALIZATION COMPLETED")
        print(f"Source timestamp: {source_timestamp}")

    except Exception as error:

        if warehouse_conn:
            warehouse_conn.rollback()

        print("Watermark initialization failed:", error)
        raise

    finally:

        if source_conn:
            source_conn.close()

        if warehouse_conn:
            warehouse_conn.close()


if __name__ == "__main__":
    main()