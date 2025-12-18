from models.db import get_connection

def create_category(name, description):


    if not name or not name.strip():
        return False, "Category name is required"
    if description is None:
        description = ""

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO category (category_name, description) VALUES (%s, %s)",
            (name.strip(), description)
        )
        conn.commit()
        category_id = cursor.lastrowid
        return True, category_id
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to create category: {str(e)}"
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

def get_all_categories():

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM category")
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get categories: {str(e)}"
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

def update_category(category_id, name, description):


    if not category_id or category_id <= 0:
        return False, "Invalid category_id: must be a positive integer"
    if not name or not name.strip():
        return False, "Category name is required"
    if description is None:
        description = ""

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE category SET category_name = %s, description = %s WHERE category_id = %s",
            (name.strip(), description, category_id)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to update category: {str(e)}"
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

def delete_category(category_id):

    if not category_id or category_id <= 0:
        return False, "Invalid category_id: must be a positive integer"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM category WHERE category_id = %s",
            (category_id,)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to delete category: {str(e)}"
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
