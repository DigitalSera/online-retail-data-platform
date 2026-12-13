from db_connection import get_warehouse_connection

try:
    connection = get_warehouse_connection()

    print("Warehouse connection successful!")
    print("Database:", connection.info.dbname)

    connection.close()

except Exception as error:
    print("Connection failed:", error)