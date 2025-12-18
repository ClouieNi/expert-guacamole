import mysql.connector
import bcrypt
import sys


def hash_text(text):
    return bcrypt.hashpw(text.encode(), bcrypt.gensalt()).decode()


def check_database():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="hotel_inventory_db"
        )
        cursor = conn.cursor()

        cursor.execute("SHOW TABLES LIKE 'admin_code'")
        table_exists = cursor.fetchone()

        if not table_exists:
            print("❌ admin_code table does not exist!")
            print("Creating admin_code table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS admin_code (
                    admin_code_hash VARCHAR(255) NOT NULL PRIMARY KEY
                )
            """)
            conn.commit()
            print("✅ admin_code table created!")

        cursor.execute("SELECT admin_code_hash FROM admin_code LIMIT 1")
        result = cursor.fetchone()

        cursor.close()
        conn.close()

        return result[0] if result else None

    except mysql.connector.Error as e:
        print(f"❌ Database error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def set_admin_code(new_code):
    if not new_code or len(new_code) < 4:
        print("❌ Admin code must be at least 4 characters long!")
        return False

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
            print(f"✅ Admin code updated successfully!")
        else:
            cursor.execute("INSERT INTO admin_code (admin_code_hash) VALUES (%s)", (code_hash,))
            print(f"✅ Admin code created successfully!")

        conn.commit()
        cursor.close()
        conn.close()

        print(f"\n📝 Admin code has been set to: '{new_code}'")
        print("\nYou can now use this code for:")
        print("  • Registering as ADMIN role")
        print("  • Resetting passwords (Forgot Password feature)")
        print("\n⚠️  Keep this code secure! You'll need it to:")
        print("  • Create admin accounts")
        print("  • Reset user passwords")

        return True

    except mysql.connector.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("Admin Code Setup Tool")
    print("=" * 60)
    print()

    existing_hash = check_database()

    if existing_hash:
        print("✅ Admin code exists in database (stored as hash)")
        print(f"   Hash preview: {existing_hash[:30]}...")
        print()
        print("⚠️  Note: The admin code is hashed and cannot be retrieved.")
        print("   If you forgot it, you can set a new one below.")
        print()

        response = input("Do you want to set a new admin code? (y/n): ").strip().lower()
        if response != 'y':
            print("\nExiting. Current admin code remains unchanged.")
            return
        print()
    else:
        print("❌ No admin code found in database.")
        print("   You need to set one to use admin features.")
        print()

    if len(sys.argv) > 1:
        new_code = sys.argv[1]
        print(f"Setting admin code from command line: '{new_code}'")
    else:
        print("Enter a new admin code (at least 4 characters):")
        new_code = input("Admin code: ").strip()

    if new_code:
        set_admin_code(new_code)
    else:
        print("❌ No admin code provided. Exiting.")


if __name__ == "__main__":
    main()

