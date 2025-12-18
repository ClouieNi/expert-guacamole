from models.db import get_connection
from datetime import datetime


def log_audit(user, action, entity, entity_id=None):
    """
    Log an audit event to the audit_log table.
    
    Args:
        user: User dict or object with 'staff_id' and 'role' attributes
        action: Action string (e.g., "CREATE_TRANSACTION", "UPDATE_TRANSACTION")
        entity: Entity type (e.g., "transaction", "item", "supplier")
        entity_id: Optional entity ID
    
    Returns:
        None (fails silently on errors)
    """
    try:
        if not user:
            return

        user_id = user.get("staff_id") if isinstance(user, dict) else getattr(user, "staff_id", None)
        role = user.get("role") if isinstance(user, dict) else getattr(user, "role", None)

        if not user_id:
            return

        success, conn = get_connection()
        if not success or not conn:
            return

        if not conn.is_connected():
            return

        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO audit_log (user_id, role, action, entity, entity_id, timestamp)
            VALUES (%s, %s, %s, %s, %s, NOW())
            """,
            (user_id, role, action, entity, entity_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"[AUDIT LOG ERROR] {e}")
        import traceback
        traceback.print_exc()

