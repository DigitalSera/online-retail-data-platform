from source_connection import get_source_connection
from incremental_extract import get_source_columns, extract_records

def main():

    connection = None

    try:
        connection = get_source_connection()
        cursor = connection.cursor()

        table = "order_items"

        # Retrieve the table's columns.
        columns = get_source_columns(cursor, table)

        # Find the earliest update timestamp and current cutoff.
        cursor.execute("""
            SELECT MIN(updated_at), CURRENT_TIMESTAMP
            FROM shop.order_items;
        """)

        watermark, cutoff = cursor.fetchone()

        print("BATCH EXTRACTION TEST")
        print("=" * 45)
        print(f"Table: {table}")
        print(f"Batch size: 1000")
        print()

        total_records = 0
        batch_number = 0

        for records in extract_records(
            cursor,
            table,
            columns,
            watermark,
            cutoff
        ):

            batch_number += 1
            batch_count = len(records)
            total_records += batch_count

            print(
                f"Batch {batch_number}: "
                f"{batch_count} records"
            )

        print("\n" + "=" * 45)
        print(f"Total batches: {batch_number}")
        print(f"Total records retrieved: {total_records}")

        print("\nBATCH EXTRACTION TEST COMPLETED.")

    except Exception as error:
        print(f"TEST FAILED: {error}")
        raise

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    main()