from db_connection import get_warehouse_connection


PRIMARY_KEYS = {
    "addresses": "address_id",
    "categories": "category_id",
    "customers": "customer_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "products": "product_id"
}


def main():

    connection = None

    try:

        connection = get_warehouse_connection()
        cursor = connection.cursor()

        print("\nINCREMENTAL PIPELINE VALIDATION")
        print("=" * 75)

        all_passed = True

        for table, primary_key in PRIMARY_KEYS.items():

            query = f"""
                SELECT COUNT(*)
                FROM (
                    SELECT "{primary_key}"
                    FROM staging."{table}"
                    GROUP BY "{primary_key}"
                    HAVING COUNT(*) > 1
                ) duplicates;
            """

            cursor.execute(query)

            duplicate_count = cursor.fetchone()[0]

            status = "PASS" if duplicate_count == 0 else "FAILED"

            if duplicate_count > 0:
                all_passed = False

            print(
                f"{table:<20}"
                f"Duplicate keys: {duplicate_count:>5} | "
                f"{status}"
            )

        print("-" * 75)

        if all_passed:
            print("RESULT: NO DUPLICATE PRIMARY KEYS FOUND.")
        else:
            print("RESULT: DUPLICATES DETECTED.")

        cursor.close()

    except Exception as error:

        print("Validation failed:", error)
        raise

    finally:

        if connection:
            connection.close()


if __name__ == "__main__":
    main()