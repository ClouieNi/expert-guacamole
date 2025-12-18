import mysql.connector
from models.staff_model import hash_text, verify_text, get_admin_code_hash


def check_admin_code():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="hotel_inventory_db"
        )
        cursor = conn.cursor()

        cursor.execute("SELECT admin_code_hash FROM admin_code LIMIT 1")
        result = cursor.fetchone()

        if result:
            print("Admin code hash exists in database.")
            print("Hash:", result[0][:50] + "...")
            print("\nTo verify an admin code, you can test it with the verify_text function.")
            print("The admin code is stored as a bcrypt hash and cannot be reversed.")
        else:
            print("No admin code found in database.")
            print("You need to insert an admin code first.")

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")


def set_admin_code(new_code):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="hotel_inventory_db"
        )
        cursor = conn.cursor()

        code_hash = hash_text(new_code)

        cursor.execute("SELECT COUNT(*) FROM admin_code")
        count = cursor.fetchone()[0]

        if count > 0:
            cursor.execute("UPDATE admin_code SET admin_code_hash = %s", (code_hash,))
            print(f"Admin code updated successfully!")
        else:
            cursor.execute("INSERT INTO admin_code (admin_code_hash) VALUES (%s)", (code_hash,))
            print(f"Admin code created successfully!")

        conn.commit()
        cursor.close()
        conn.close()

        print(f"\nAdmin code has been set. You can now use '{new_code}' for:")
        print("- Registering as ADMIN")
        print("- Resetting passwords")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        new_code = sys.argv[1]
        set_admin_code(new_code)
    else:
        check_admin_code()
        print("\nTo set a new admin code, run:")
        print("python check_admin_code.py YOUR_ADMIN_CODE")

