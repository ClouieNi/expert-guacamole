from models.db import get_connection

def create_item(name, category_id, supplier_id, quantity, min_stock, is_returnable):

    if not name or not name.strip():
        return False, "Item name is required"
    if not category_id or category_id <= 0:
        return False, "Invalid category_id: must be a positive integer"
    if not supplier_id or supplier_id <= 0:
        return False, "Invalid supplier_id: must be a positive integer"
    if quantity is None or quantity < 0:
        return False, "Quantity must be a non-negative number"
    if min_stock is None or min_stock < 0:
        return False, "Minimum stock must be a non-negative number"
    if is_returnable is None:
        is_returnable = False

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
            INSERT INTO item (
                item_name, category_id, supplier_id, quantity, min_stock, is_returnable
            ) VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (name.strip(), category_id, supplier_id, quantity, min_stock, is_returnable)
        )
        conn.commit()
        item_id = cursor.lastrowid
        return True, item_id
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to create item: {str(e)}"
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

def get_all_items(search_term=None):

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)


        if search_term and search_term.strip():
            search_pattern = f"%{search_term.strip()}%"
            cursor.execute(
                """
                SELECT 
                    i.item_id,
                    i.item_name,
                    i.category_id,
                    c.category_name,
                    i.supplier_id,
                    s.supplier_name,
                    i.quantity,
                    i.min_stock,
                    i.is_returnable
                FROM item i
                LEFT JOIN category c ON i.category_id = c.category_id
                LEFT JOIN supplier s ON i.supplier_id = s.supplier_id
                WHERE LOWER(i.item_name) LIKE LOWER(%s)
                ORDER BY i.item_name
                """,
                (search_pattern,)
            )
        else:
            cursor.execute(
                """
                SELECT 
                    i.item_id,
                    i.item_name,
                    i.category_id,
                    c.category_name,
                    i.supplier_id,
                    s.supplier_name,
                    i.quantity,
                    i.min_stock,
                    i.is_returnable
                FROM item i
                LEFT JOIN category c ON i.category_id = c.category_id
                LEFT JOIN supplier s ON i.supplier_id = s.supplier_id
                ORDER BY i.item_name
                """
            )
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get items: {str(e)}"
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

def update_item(item_id, name, category_id, supplier_id, quantity, min_stock, is_returnable):

    if not item_id or item_id <= 0:
        return False, "Invalid item_id: must be a positive integer"
    if not name or not name.strip():
        return False, "Item name is required"
    if not category_id or category_id <= 0:
        return False, "Invalid category_id: must be a positive integer"
    if not supplier_id or supplier_id <= 0:
        return False, "Invalid supplier_id: must be a positive integer"
    if quantity is None or quantity < 0:
        return False, "Quantity must be a non-negative number"
    if min_stock is None or min_stock < 0:
        return False, "Minimum stock must be a non-negative number"
    if is_returnable is None:
        is_returnable = False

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
            UPDATE item
            SET item_name = %s,
                category_id = %s,
                supplier_id = %s,
                quantity = %s,
                min_stock = %s,
                is_returnable = %s
            WHERE item_id = %s
            """,
            (name.strip(), category_id, supplier_id, quantity, min_stock, is_returnable, item_id)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to update item: {str(e)}"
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

def delete_item(item_id):

    if not item_id or item_id <= 0:
        return False, "Invalid item_id: must be a positive integer"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM item WHERE item_id = %s",
            (item_id,)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to delete item: {str(e)}"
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
