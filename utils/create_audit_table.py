from models.db import get_connection


def create_audit_log_table():
    conn = None
    cursor = None
    try:
        success, conn = get_connection()
        if not success:
            print(f"Failed to connect: {conn}")
            return False

        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                audit_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                role VARCHAR(50),
                action VARCHAR(50),
                entity VARCHAR(50),
                entity_id INT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("Audit log table created successfully.")
        return True
    except Exception as e:
        print(f"Error creating audit log table: {e}")
        if conn:
            conn.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    create_audit_log_table()

