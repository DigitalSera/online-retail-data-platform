from source_connection import get_source_connection

try:
    connection = get_source_connection()

    print("Supabase connection successful!")
    print("Connected database:", connection.info.dbname)

    connection.close()

except Exception as error:
    print("Supabase connection failed.")
    print("Error:", error)