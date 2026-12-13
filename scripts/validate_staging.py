from db_connection import get_warehouse_connection

EXPECTED_COUNTS = {
    "addresses": 465,
    "categories": 8,
    "customers": 310,
    "order_items": 3651,
    "orders": 1500,
    "payments": 1583,
    "products": 48
}


def main():

    connection = None

    try:
        connection = get_warehouse_connection()
        cursor = connection.cursor()

        print("\nSTAGING DATA VALIDATION")
        print("=" * 75)

        total_records = 0
        all_passed = True

        for table, expected_count in EXPECTED_COUNTS.items():

            query = f'SELECT COUNT(*) FROM staging."{table}"'

            cursor.execute(query)
            actual_count = cursor.fetchone()[0]

            status = (
                "PASS"
                if actual_count == expected_count
                else "FAILED"
            )

            if status == "FAILED":
                all_passed = False

            total_records += actual_count

            print(
                f"{table:<20}"
                f"Expected: {expected_count:>8,} | "
                f"Actual: {actual_count:>8,} | "
                f"{status}"
            )

        print("-" * 75)
        print(f"Total records in staging: {total_records:,}")

        if all_passed:
            print("\nRESULT: ALL SEVEN TABLES PASSED VALIDATION.")
        else:
            print("\nRESULT: VALIDATION ISSUES DETECTED.")

        cursor.close()

    except Exception as error:
        print("Validation failed:", error)

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    main()