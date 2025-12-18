import bcrypt
from models.db import get_connection


def hash_text(text):
    try:
        return bcrypt.hashpw(text.encode(), bcrypt.gensalt()).decode()
    except Exception as e:
        print(f"Error hashing text: {e}")
        return None


def verify_text(text, hashed):
    try:
        if not text or not hashed:
            return False
        return bcrypt.checkpw(text.encode(), hashed.encode())
    except Exception as e:
        print(f"Error verifying text: {e}")
        return False


def get_admin_code_hash():
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute("SELECT admin_code_hash FROM admin_code LIMIT 1")
        result = cursor.fetchone()
        if result and result[0]:
            return True, result[0]
        else:
            return False, "Admin code hash not found"
    except Exception as e:
        error_msg = f"Failed to get admin code hash: {str(e)}"
        print(error_msg)
        return False, error_msg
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


def validate_password(password):
    """Validate password meets requirements"""
    if not password:
        return False, "Password is required"
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    return True, "Password is valid"


def register(first_name, last_name, email, phone, username, password, role, admin_code=None):
    """Register a new user with validation"""
    is_valid, error_msg = validate_password(password)
    if not is_valid:
        return False, error_msg

    # Accept ADMIN/STAFF from UI, but normalize to lowercase for DB
    valid_roles_ui = ["ADMIN", "STAFF"]
    if role not in valid_roles_ui:
        return False, f"Invalid role: must be one of {valid_roles_ui}"
    
    # Normalize to lowercase for database storage
    normalized_role = role.strip().upper()
    if normalized_role == "ADMIN":
        normalized_role = "admin"
    elif normalized_role == "STAFF":
        normalized_role = "staff"

    # Validate admin code for admin registration
    if normalized_role == "admin":
        if not admin_code:
            return False, "Admin code is required for Admin registration"
        
        success, result = get_admin_code_hash()
        if not success:
            return False, "Admin registration is not configured"
        
        stored_hash = result
        if not stored_hash:
            return False, "Admin override not set"
        if not verify_text(admin_code, stored_hash):
            return False, "Invalid admin code"

    success, result = register_user(first_name, last_name, email, phone, username, password, normalized_role)
    if not success:
        return False, result

    return True, "Registration successful"


def forgot_password(username, admin_code, new_password):
    """Reset password with admin code verification"""
    if not username or not username.strip():
        return False, "Username is required"
    if not admin_code:
        return False, "Admin code is required"
    if not new_password:
        return False, "New password is required"

    is_valid, error_msg = validate_password(new_password)
    if not is_valid:
        return False, error_msg

    success, result = get_admin_code_hash()
    if not success:
        return False, result

    stored_hash = result
    if not stored_hash:
        return False, "Admin override not set"
    if not verify_text(admin_code, stored_hash):
        return False, "Invalid admin code"

    success, result = get_user_by_username(username)
    if not success:
        return False, result

    user = result
    if not user:
        return False, "User not found"

    success, result = update_password(username, new_password)
    if not success:
        return False, result

    return True, "Password updated"


def register_user(first_name, last_name, email, phone, username, password, role):
    if not first_name or not first_name.strip():
        return False, "First name is required"
    if not last_name or not last_name.strip():
        return False, "Last name is required"
    if not email or not email.strip():
        return False, "Email is required"
    if not username or not username.strip():
        return False, "Username is required"
    if not password:
        return False, "Password is required"
    if not role:
        return False, "Role is required"

    password_hash = hash_text(password)
    if not password_hash:
        return False, "Failed to hash password"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        # Normalize role to lowercase (admin/staff)
        normalized_role = role.strip().lower() if role else None
        if normalized_role not in ["admin", "staff"]:
            return False, f"Invalid role: must be 'admin' or 'staff' (got: {role})"

        cursor.execute(
            """
            INSERT INTO staff (first_name, last_name, email, phone, username, password_hash, role)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (first_name.strip(), last_name.strip(), email.strip(), phone, username.strip(), password_hash,
             normalized_role)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to register user: {str(e)}"
        print(error_msg)
        return False, error_msg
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


def login(username, password):
    """Authenticate user with username and password"""
    if not username or not username.strip():
        return False, "Username is required"
    if not password:
        return False, "Password is required"

    success, result = get_user_by_username(username)
    if not success:
        return False, result

    user = result
    if not user:
        return False, "User not found"

    if not user.get("is_active", False):
        return False, "Account inactive"

    password_hash = user.get("password_hash")
    if not password_hash:
        return False, "Invalid user data"

    if not verify_text(password, password_hash):
        return False, "Invalid password"

    return True, user


def get_user_by_username(username):
    if not username or not username.strip():
        return False, "Username is required"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT staff_id,
                   first_name,
                   last_name,
                   email,
                   phone,
                   username,
                   password_hash,
                   role,
                   is_active
            FROM staff
            WHERE username = %s
            """,
            (username.strip(),)
        )
        user = cursor.fetchone()
        return True, user
    except Exception as e:
        error_msg = f"Failed to get user: {str(e)}"
        print(error_msg)
        return False, error_msg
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


def get_staff_profile(staff_id):
    if not staff_id or staff_id <= 0:
        return False, "Invalid staff_id: must be a positive integer"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        if not conn.is_connected():
            return False, "Database connection not established"

        cursor = conn.cursor(dictionary=True)

        staff_data = None
        try:
            cursor.execute(
                """
                SELECT staff_id,
                       first_name,
                       last_name,
                       username,
                       email,
                       role,
                       is_active,
                       created_at as date_joined,
                       last_login
                FROM staff
                WHERE staff_id = %s
                """,
                (staff_id,)
            )
            staff_data = cursor.fetchone()
        except Exception:
            try:
                cursor.execute(
                    """
                    SELECT staff_id,
                           first_name,
                           last_name,
                           username,
                           email,
                           role,
                           is_active
                    FROM staff
                    WHERE staff_id = %s
                    """,
                    (staff_id,)
                )
                staff_data = cursor.fetchone()
            except Exception as e:
                print(f"Error querying staff: {e}")
                import traceback
                traceback.print_exc()
                return False, f"Failed to get staff information: {str(e)}"

        if not staff_data:
            return False, "Staff not found"

        total_transactions = 0
        try:
            cursor.execute(
                """
                SELECT COUNT(*) as total
                FROM transactions
                WHERE staff_id = %s
                """,
                (staff_id,)
            )
            trans_result = cursor.fetchone()
            if trans_result and 'total' in trans_result:
                total_transactions = int(trans_result['total']) if trans_result['total'] else 0
        except Exception as e:
            print(f"Error counting transactions: {e}")

            total_transactions = 0

        profile = {
            "staff_id": staff_data.get('staff_id'),
            "first_name": staff_data.get('first_name', ''),
            "last_name": staff_data.get('last_name', ''),
            "username": staff_data.get('username', ''),
            "email": staff_data.get('email'),
            "role": staff_data.get('role', ''),
            "is_active": bool(staff_data.get('is_active', False)),
            "total_transactions": total_transactions,
            "date_joined": staff_data.get('date_joined'),
            "last_login": staff_data.get('last_login')
        }

        return True, profile
    except Exception as e:
        error_msg = f"Failed to get staff profile: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return False, error_msg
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


def update_password(username, new_password):
    if not username or not username.strip():
        return False, "Username is required"
    if not new_password:
        return False, "New password is required"

    password_hash = hash_text(new_password)
    if not password_hash:
        return False, "Failed to hash password"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE staff
            SET password_hash = %s
            WHERE username = %s
            """,
            (password_hash, username.strip())
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to update password: {str(e)}"
        print(error_msg)
        return False, error_msg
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
