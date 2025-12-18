import mysql.connector
from mysql.connector import Error


def get_connection():
    conn = None
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="hotel_inventory_db"
        )
        if connection and connection.is_connected():
            return True, connection
        else:
            return False, "Database connection failed: connection object is None or not connected"
    except Error as e:
        error_msg = f"Error connecting to MySQL: {str(e)}"
        print(error_msg)
        return False, error_msg
    except Exception as e:
        error_msg = f"Unexpected error connecting to database: {str(e)}"
        print(error_msg)
        return False, error_msg


def test_connection():
    try:
        success, result = get_connection()
        if success and result:
            conn = result
            try:
                if conn.is_connected():
                    cursor = conn.cursor()
                    cursor.execute("SELECT 1")
                    cursor.close()
                    conn.close()
                    return True, "Database connection successful"
                else:
                    return False, "Database connection failed: not connected"
            except Exception as e:
                try:
                    if conn:
                        conn.close()
                except:
                    pass
                return False, f"Database test error: {str(e)}"
        else:
            return False, result  # result is error message
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"
