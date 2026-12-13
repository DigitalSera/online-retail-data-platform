from source_connection import get_source_connection
from db_connection import get_warehouse_connection

from psycopg2 import sql
from psycopg2.extras import execute_values


# Tables to extract from the source database
TABLES = [
    "addresses",
    "categories",
    "customers",
    "order_items",
    "orders",
    "payments",
    "products"
]

# Candidate primary keys validated during source assessment
PRIMARY_KEYS = {
    "addresses": "address_id",
    "categories": "category_id",
    "customers": "customer_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "products": "product_id"
}

# PostgreSQL data type mapping
DATA_TYPES = {
    "bigint": "BIGINT",
    "integer": "INTEGER",
    "text": "TEXT",
    "boolean": "BOOLEAN",
    "date": "DATE",
    "numeric": "NUMERIC",
    "timestamp with time zone": "TIMESTAMPTZ"
}


def get_table_columns(source_cursor, table):

    source_cursor.execute("""
        SELECT
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'shop'
          AND table_name = %s
        ORDER BY ordinal_position;
    """, (table,))

    return source_cursor.fetchall()


def create_staging_table(
    warehouse_cursor,
    table,
    columns
):

    column_definitions = []

    for column_name, data_type, nullable in columns:

        if data_type not in DATA_TYPES:
            raise ValueError(
                f"Unsupported data type: {data_type} "
                f"in table {table}"
            )

        mapped_type = DATA_TYPES[data_type]

        definition = sql.SQL("{} {}").format(
            sql.Identifier(column_name),
            sql.SQL(mapped_type)
        )

        if nullable == "NO":
            definition += sql.SQL(" NOT NULL")

        column_definitions.append(definition)

    primary_key = PRIMARY_KEYS[table]

    column_definitions.append(
        sql.SQL("PRIMARY KEY ({})").format(
            sql.Identifier(primary_key)
        )
    )

    create_query = sql.SQL("""
        CREATE TABLE IF NOT EXISTS staging.{} ({})
    """).format(
        sql.Identifier(table),
        sql.SQL(", ").join(column_definitions)
    )

    warehouse_cursor.execute(create_query)


def extract_and_load(
    source_cursor,
    warehouse_cursor,
    table
):

    print(f"\nStarting extraction: {table}")

    # Retrieve source table structure
    columns = get_table_columns(source_cursor, table)

    if not columns:
        raise ValueError(
            f"No columns found for source table: {table}"
        )

    column_names = [column[0] for column in columns]

    # Create corresponding staging table
    create_staging_table(
        warehouse_cursor,
        table,
        columns
    )

    # Clear previous contents for this initial full load
    warehouse_cursor.execute(
        sql.SQL("TRUNCATE TABLE staging.{}").format(
            sql.Identifier(table)
        )
    )

    # Select all source records
    source_query = sql.SQL(
        "SELECT {} FROM shop.{}"
    ).format(
        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in column_names
        ),
        sql.Identifier(table)
    )

    source_cursor.execute(source_query)

    # Prepare destination insert
    insert_query = sql.SQL("""
        INSERT INTO staging.{} ({})
        VALUES %s
    """).format(
        sql.Identifier(table),
        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in column_names
        )
    )

    total_loaded = 0

    # Extract and load records in batches
    while True:

        rows = source_cursor.fetchmany(1000)

        if not rows:
            break

        execute_values(
            warehouse_cursor,
            insert_query.as_string(warehouse_cursor.connection),
            rows,
            page_size=1000
        )

        total_loaded += len(rows)

    print(
        f"Completed: {table} | "
        f"Records loaded: {total_loaded:,}"
    )

    return total_loaded


def main():

    source_connection = None
    warehouse_connection = None

    try:

        print("=" * 65)
        print("ONLINE RETAIL DATA EXTRACTION PIPELINE")
        print("=" * 65)

        source_connection = get_source_connection()
        warehouse_connection = get_warehouse_connection()

        source_cursor = source_connection.cursor()
        warehouse_cursor = warehouse_connection.cursor()

        total_records = 0

        for table in TABLES:

            try:

                records_loaded = extract_and_load(
                    source_cursor,
                    warehouse_cursor,
                    table
                )

                warehouse_connection.commit()

                total_records += records_loaded

            except Exception:

                warehouse_connection.rollback()
                raise

        print("\n" + "=" * 65)
        print("INITIAL FULL LOAD COMPLETED SUCCESSFULLY")
        print("=" * 65)

        print(f"Tables processed: {len(TABLES)}")
        print(f"Total records loaded: {total_records:,}")

        source_cursor.close()
        warehouse_cursor.close()

    except Exception as error:

        if warehouse_connection:
            warehouse_connection.rollback()

        print("\nPIPELINE FAILED")
        print("Error:", error)

    finally:

        if source_connection:
            source_connection.close()

        if warehouse_connection:
            warehouse_connection.close()


if __name__ == "__main__":
    main()