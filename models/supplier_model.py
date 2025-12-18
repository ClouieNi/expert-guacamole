from models.db import get_connection

def create_supplier(name, contact_info):


    if not name or not name.strip():
        return False, "Supplier name is required"
    if contact_info is None:
        contact_info = ""

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO supplier (supplier_name, contact_info) VALUES (%s, %s)",
            (name.strip(), contact_info)
        )
        conn.commit()
        supplier_id = cursor.lastrowid
        return True, supplier_id
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to create supplier: {str(e)}"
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

def get_all_suppliers():

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM supplier")
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get suppliers: {str(e)}"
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

def update_supplier(supplier_id, name, contact_info):


    if not supplier_id or supplier_id <= 0:
        return False, "Invalid supplier_id: must be a positive integer"
    if not name or not name.strip():
        return False, "Supplier name is required"
    if contact_info is None:
        contact_info = ""

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE supplier SET supplier_name = %s, contact_info = %s WHERE supplier_id = %s",
            (name.strip(), contact_info, supplier_id)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to update supplier: {str(e)}"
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

def delete_supplier(supplier_id):

    if not supplier_id or supplier_id <= 0:
        return False, "Invalid supplier_id: must be a positive integer"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM supplier WHERE supplier_id = %s",
            (supplier_id,)
        )
        conn.commit()
        return True, None
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to delete supplier: {str(e)}"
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
