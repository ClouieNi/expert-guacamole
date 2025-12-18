from datetime import datetime


def log_security_event(event_type, message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[SECURITY] {timestamp} | {event_type} | {message}")


def log_audit_event(user, action, entity, entity_id=None):
    role = user.get("role") if isinstance(user, dict) else getattr(user, "role", "unknown")
    user_id = user.get("staff_id") if isinstance(user, dict) else getattr(user, "staff_id", None)
    if not user_id:
        user_id = user.get("user_id") if isinstance(user, dict) else getattr(user, "user_id", None)

    conn = None
    cursor = None
    try:
        from models.db import get_connection
        success, conn = get_connection()
        if not success:
            log_security_event("AUDIT_LOG_FAILED", f"Failed to log {action} for {entity}")
            return

        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO audit_log (user_id, role, action, entity, entity_id, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (user_id, role, action, entity, entity_id, datetime.now())
        )
        conn.commit()
    except Exception as e:
        log_security_event("AUDIT_LOG_ERROR", f"Error logging audit: {str(e)}")
    finally:
        try:
            if cursor:
                cursor.close()
        except:
            pass
        try:
            if conn and conn.is_connected():
                conn.close()
        except:
            pass

