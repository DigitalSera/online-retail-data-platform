import logging
from pathlib import Path

from psycopg2 import sql
from psycopg2.extras import execute_values

from source_connection import get_source_connection
from db_connection import get_warehouse_connection


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

TABLES = [
    "addresses",
    "categories",
    "customers",
    "order_items",
    "orders",
    "payments",
    "products"
]

PRIMARY_KEYS = {
    "addresses": "address_id",
    "categories": "category_id",
    "customers": "customer_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "products": "product_id"
}

OVERLAP_DAYS = 7
BATCH_SIZE = 1000


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "incremental_extraction.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# FETCH SOURCE COLUMNS
# --------------------------------------------------

def get_source_columns(cursor, table):

    cursor.execute(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'shop'
        AND table_name = %s
        ORDER BY ordinal_position;
        """,
        (table,)
    )

    columns = [row[0] for row in cursor.fetchall()]

    if not columns:
        raise ValueError(f"No columns found for source table: {table}")

    return columns


# --------------------------------------------------
# FETCH WATERMARK
# --------------------------------------------------

def get_watermark(cursor, table):

    cursor.execute(
        """
        SELECT last_updated_at
        FROM staging.etl_watermarks
        WHERE table_name = %s;
        """,
        (table,)
    )

    result = cursor.fetchone()

    if result is None:
        raise ValueError(f"No watermark found for {table}")

    return result[0]


# --------------------------------------------------
# FETCH SOURCE CUTOFF
# --------------------------------------------------

def get_source_cutoff(cursor):

    cursor.execute("SELECT CURRENT_TIMESTAMP")

    return cursor.fetchone()[0]


# --------------------------------------------------
# EXTRACT INCREMENTAL RECORDS
# --------------------------------------------------

def extract_records(source_cursor, table, columns, watermark, cutoff):

    # Calculate the seven-day overlap.
    source_cursor.execute(
        """
        SELECT %s::timestamptz - INTERVAL '7 days';
        """,
        (watermark,)
    )

    overlap_watermark = source_cursor.fetchone()[0]

    query = sql.SQL("""
        SELECT {columns}
        FROM shop.{table}
        WHERE updated_at >= %s
        AND updated_at <= %s
        ORDER BY updated_at ASC;
    """).format(
        columns=sql.SQL(", ").join(
            sql.Identifier(column) for column in columns
        ),
        table=sql.Identifier(table)
    )

    # Use a named cursor to fetch records from the server in batches.
    batch_cursor = source_cursor.connection.cursor(
        name=f"incremental_{table}"
    )

    try:
        batch_cursor.itersize = BATCH_SIZE

        batch_cursor.execute(
            query,
            (overlap_watermark, cutoff)
        )

        while True:
            records = batch_cursor.fetchmany(BATCH_SIZE)

            if not records:
                break

            yield records

    finally:
        batch_cursor.close()


# --------------------------------------------------
# UPSERT INTO STAGING
# --------------------------------------------------

def upsert_records(
    warehouse_cursor,
    table,
    columns,
    records,
    primary_key
):

    if not records:
        return 0

    column_identifiers = [
        sql.Identifier(column) for column in columns
    ]

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    insert_query = sql.SQL("""
        INSERT INTO staging.{table} ({columns})
        VALUES %s
        ON CONFLICT ({primary_key})
        DO UPDATE SET
        {updates};
    """).format(
        table=sql.Identifier(table),
        columns=sql.SQL(", ").join(column_identifiers),
        primary_key=sql.Identifier(primary_key),
        updates=sql.SQL(", ").join(
            sql.SQL("{} = EXCLUDED.{}").format(
                sql.Identifier(column),
                sql.Identifier(column)
            )
            for column in update_columns
        )
    )

    execute_values(
        warehouse_cursor,
        insert_query.as_string(warehouse_cursor.connection),
        records,
        page_size=BATCH_SIZE
    )

    return len(records)


# --------------------------------------------------
# UPDATE WATERMARK
# --------------------------------------------------

def update_watermark(
    warehouse_cursor,
    table,
    cutoff,
    rows_extracted
):

    warehouse_cursor.execute(
        """
        UPDATE staging.etl_watermarks
        SET
            last_updated_at = %s,
            last_extracted_at = CURRENT_TIMESTAMP,
            rows_extracted = %s,
            updated_at = CURRENT_TIMESTAMP
        WHERE table_name = %s;
        """,
        (cutoff, rows_extracted, table)
    )


# --------------------------------------------------
# PROCESS ONE TABLE
# --------------------------------------------------

def process_table(
    table,
    source_cursor,
    warehouse_cursor,
    cutoff
):

    print(f"\nProcessing: {table}")

    logging.info("Starting extraction: %s", table)

    columns = get_source_columns(source_cursor, table)

    watermark = get_watermark(warehouse_cursor, table)

    loaded_count = 0

    for records in extract_records(
        source_cursor,
        table,
        columns,
        watermark,
        cutoff
    ):

        batch_count = upsert_records(
            warehouse_cursor,
            table,
            columns,
            records,
            PRIMARY_KEYS[table]
        )

        loaded_count += batch_count

    update_watermark(
        warehouse_cursor,
        table,
        cutoff,
        loaded_count
    )

    warehouse_cursor.connection.commit()

    print(
        f"Completed: {table} | "
        f"Records processed: {loaded_count:,}"
    )

    logging.info(
        "Completed extraction: %s | Records processed: %s",
        table,
        loaded_count
    )

# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def main():

    source_connection = None
    warehouse_connection = None

    try:

        print("\nONLINE RETAIL INCREMENTAL EXTRACTION")
        print("=" * 65)

        source_connection = get_source_connection()
        warehouse_connection = get_warehouse_connection()

        source_cursor = source_connection.cursor()
        warehouse_cursor = warehouse_connection.cursor()

        cutoff = get_source_cutoff(source_cursor)

        print(f"Extraction cutoff: {cutoff}")

        total_tables = 0
        failed_tables = []

        for table in TABLES:

            try:

                process_table(
                    table,
                    source_cursor,
                    warehouse_cursor,
                    cutoff
                )

                total_tables += 1

            except Exception as error:

                warehouse_connection.rollback()

                try:
                    source_connection.rollback()
                except Exception:
                    logging.exception("Could not recover source connection")

                failed_tables.append(table)

                logging.exception(
                    "Extraction failed for %s", table
                )

                print(f"FAILED: {table} | {error}")

        print("\n" + "=" * 65)
        print("INCREMENTAL EXTRACTION SUMMARY")
        print("=" * 65)

        print(f"Successful tables: {total_tables}/7")
        print(f"Failed tables: {len(failed_tables)}")

        if failed_tables:
            print("Failed:", ", ".join(failed_tables))
            raise RuntimeError(
                "One or more tables failed extraction."
            )

        print("\nINCREMENTAL EXTRACTION COMPLETED SUCCESSFULLY.")

    except Exception as error:

        logging.exception("Pipeline failed")

        print("\nPIPELINE ERROR:", error)
        raise

    finally:

        if source_connection:
            source_connection.close()

        if warehouse_connection:
            warehouse_connection.close()


if __name__ == "__main__":
    main()