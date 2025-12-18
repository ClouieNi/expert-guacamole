from models.db import get_connection
from utils.transaction_constants import (
    is_valid_transaction_type,
    normalize_transaction_type,
    increases_stock,
    decreases_stock
)

def add_transaction(invoice_id, item_id, staff_id, transaction_type, quantity, remarks):

    if not invoice_id or invoice_id <= 0:
        return False, "Invalid invoice_id"
    if not item_id or item_id <= 0:
        return False, "Invalid item_id"
    if not staff_id or staff_id <= 0:
        return False, "Invalid staff_id"
    
    # Normalize and validate transaction type
    normalized_type = normalize_transaction_type(transaction_type)
    if not normalized_type:
        return False, f"Invalid transaction type: {transaction_type}. Must be one of: STOCK_IN, STOCK_OUT, RETURN, DAMAGED, EXPIRED"
    
    transaction_type = normalized_type
    
    if quantity is None or quantity <= 0:
        return False, "Quantity must be positive"
    if remarks is None:
        remarks = ""

    conn = None
    cursor = None

    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()

        cursor.execute(
            "SELECT quantity FROM item WHERE item_id = %s FOR UPDATE",
            (item_id,)
        )
        row = cursor.fetchone()
        if not row:
            return False, "Item does not exist"

        current_qty = int(row[0])

        # Check stock availability for decreasing transaction types
        if decreases_stock(transaction_type) and current_qty < quantity:
            return False, "Insufficient stock"

        # Update stock based on transaction type
        if increases_stock(transaction_type):
            # STOCK_IN, RETURN increase stock
            cursor.execute(
                "UPDATE item SET quantity = quantity + %s WHERE item_id = %s",
                (quantity, item_id)
            )
        elif decreases_stock(transaction_type):
            # STOCK_OUT, DAMAGED, EXPIRED decrease stock
            cursor.execute(
                "UPDATE item SET quantity = quantity - %s WHERE item_id = %s",
                (quantity, item_id)
            )

        cursor.execute(
            """
            INSERT INTO transactions
            (invoice_id, item_id, staff_id, transaction_type, quantity, remarks)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (invoice_id, item_id, staff_id, transaction_type, quantity, remarks)
        )

        conn.commit()
        transaction_id = cursor.lastrowid

        from models.transaction_model import notify_transaction_change
        notify_transaction_change()

        return True, transaction_id

    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Transaction failed: {str(e)}"

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_transactions_by_invoice(invoice_id):

    if not invoice_id or invoice_id <= 0:
        return False, "Invalid invoice_id: must be a positive integer"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM transactions WHERE invoice_id = %s ORDER BY transaction_date DESC",
            (invoice_id,)
        )
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get transactions by invoice: {str(e)}"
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

def get_monthly_transactions(month, year):

    if not month or month < 1 or month > 12:
        return False, "Invalid month: must be between 1 and 12"
    if not year or year < 1900:
        return False, "Invalid year"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM transactions WHERE MONTH(transaction_date) = %s AND YEAR(transaction_date) = %s ORDER BY transaction_date DESC",
            (month, year)
        )
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get monthly transactions: {str(e)}"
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

def get_monthly_report(month, year):

    if not month or month < 1 or month > 12:
        return False, "Invalid month: must be between 1 and 12"
    if not year or year < 1900:
        return False, "Invalid year"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM transactions WHERE MONTH(transaction_date) = %s AND YEAR(transaction_date) = %s ORDER BY transaction_date DESC",
            (month, year)
        )
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get monthly report: {str(e)}"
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

def get_all_transactions_for_report(start_date=None, end_date=None):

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
        
        query = """
            SELECT 
                t.transaction_id,
                i.item_name,
                t.transaction_date,
                t.transaction_type,
                t.quantity,
                t.remarks
            FROM transactions t
            JOIN item i ON t.item_id = i.item_id
        """
        
        conditions = []
        params = []
        
        if start_date:
            conditions.append("DATE(t.transaction_date) >= %s")
            params.append(start_date)
        
        if end_date:
            conditions.append("DATE(t.transaction_date) <= %s")
            params.append(end_date)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY t.transaction_date DESC, t.transaction_id DESC"
        
        cursor.execute(query, params)
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get transactions for report: {str(e)}"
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

def get_transactions_by_ids(transaction_ids):
    """Get transactions by their IDs for export functionality"""
    if not transaction_ids or len(transaction_ids) == 0:
        return True, []
    
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, "DB connection failed"
        
        conn = result
        cursor = conn.cursor(dictionary=True)
        placeholders = ",".join(["%s"] * len(transaction_ids))
        
        query = f"""
            SELECT 
                t.transaction_id,
                i.item_name,
                t.transaction_date,
                t.transaction_type,
                t.quantity,
                t.remarks
            FROM transactions t
            JOIN item i ON t.item_id = i.item_id
            WHERE t.transaction_id IN ({placeholders})
            ORDER BY t.transaction_date DESC, t.transaction_id DESC
        """
        
        cursor.execute(query, transaction_ids)
        rows = cursor.fetchall()
        
        return True, rows if rows else []
    except Exception as e:
        error_msg = f"Failed to get transactions by IDs: {str(e)}"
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

def get_all_transactions(search_term=None):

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
                    t.transaction_id,
                    i.item_name,
                    t.transaction_date,
                    t.transaction_type,
                    t.quantity,
                    t.remarks
                FROM transactions t
                JOIN item i ON t.item_id = i.item_id
                WHERE LOWER(i.item_name) LIKE LOWER(%s)
                ORDER BY t.transaction_date DESC, t.transaction_id DESC
                """,
                (search_pattern,)
            )
        else:
            cursor.execute(
                """
                SELECT 
                    t.transaction_id,
                    i.item_name,
                    t.transaction_date,
                    t.transaction_type,
                    t.quantity,
                    t.remarks
                FROM transactions t
                JOIN item i ON t.item_id = i.item_id
                ORDER BY t.transaction_date DESC, t.transaction_id DESC
                """
            )
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get all transactions: {str(e)}"
        print(error_msg)

def get_orders_paginated(limit=25, offset=0, search_term=None):
    from utils.debug_logger import debug_log

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            debug_log("ORDERS_DB", result)
            return False, []

        conn = result
        cursor = conn.cursor(dictionary=True)

        sql = """
            SELECT 
                t.transaction_id,
                i.item_name,
                t.transaction_date,
                t.transaction_type,
                t.quantity,
                t.remarks
            FROM transactions t
            JOIN item i ON t.item_id = i.item_id
        """

        params = []

        if search_term and search_term.strip():
            sql += " WHERE LOWER(i.item_name) LIKE LOWER(%s)"
            params.append(f"%{search_term.strip()}%")

        sql += " ORDER BY t.transaction_date DESC, t.transaction_id DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])

        cursor.execute(sql, params)
        data = cursor.fetchall()

        debug_log("ORDERS_DB", f"Loaded {len(data)} rows (limit={limit}, offset={offset})")

        return True, data if data else []

    except Exception as e:
        debug_log("ORDERS_DB_ERROR", str(e))
        import traceback
        traceback.print_exc()
        return False, []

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

def get_orders_totals():
    from models.db import get_connection
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return 0, 0

        conn = result
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM transactions")
        total_orders = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COALESCE(SUM(quantity), 0) FROM transactions")
        total_quantity = cursor.fetchone()[0] or 0

        return total_orders, total_quantity
    except Exception as e:
        print(f"Error getting orders totals: {e}")
        return 0, 0
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_transaction_by_id(transaction_id):

    if not transaction_id or transaction_id <= 0:
        return False, "Invalid transaction_id: must be a positive integer"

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
            SELECT 
                t.*,
                i.invoice_number
            FROM transactions t
            LEFT JOIN invoice i ON t.invoice_id = i.invoice_id
            WHERE t.transaction_id = %s
            """,
            (transaction_id,)
        )
        transaction = cursor.fetchone()
        if transaction:
            return True, transaction
        else:
            return False, "Transaction not found"
    except Exception as e:
        error_msg = f"Failed to get transaction: {str(e)}"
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

def update_transaction(transaction_id, invoice_id, item_id, staff_id, transaction_type, quantity, remarks):

    if not transaction_id or transaction_id <= 0:
        return False, "Invalid transaction_id"
    if not invoice_id or invoice_id <= 0:
        return False, "Invalid invoice_id"
    if not item_id or item_id <= 0:
        return False, "Invalid item_id"
    if not staff_id or staff_id <= 0:
        return False, "Invalid staff_id"
    
    # Normalize and validate transaction type
    normalized_type = normalize_transaction_type(transaction_type)
    if not normalized_type:
        return False, f"Invalid transaction type: {transaction_type}. Must be one of: STOCK_IN, STOCK_OUT, RETURN, DAMAGED, EXPIRED"
    
    transaction_type = normalized_type
    
    if quantity is None or quantity <= 0:
        return False, "Quantity must be positive"
    if remarks is None:
        remarks = ""

    conn = None
    cursor = None

    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()

        cursor.execute(
            "SELECT item_id, transaction_type, quantity FROM transactions WHERE transaction_id = %s FOR UPDATE",
            (transaction_id,)
        )
        old = cursor.fetchone()
        if not old:
            return False, "Transaction not found"

        old_item_id, old_type, old_qty = old

        cursor.execute(
            "SELECT quantity FROM item WHERE item_id = %s FOR UPDATE",
            (old_item_id,)
        )
        current_qty = cursor.fetchone()[0]

        # Reverse the old transaction's stock effect
        if increases_stock(old_type):
            current_qty -= old_qty
        elif decreases_stock(old_type):
            current_qty += old_qty

        # Check stock availability for decreasing transaction types
        if decreases_stock(transaction_type) and current_qty < quantity:
            return False, "Insufficient stock"

        cursor.execute(
            "UPDATE item SET quantity = %s WHERE item_id = %s",
            (current_qty, old_item_id)
        )

        # Apply the new transaction's stock effect
        if increases_stock(transaction_type):
            cursor.execute(
                "UPDATE item SET quantity = quantity + %s WHERE item_id = %s",
                (quantity, item_id)
            )
        elif decreases_stock(transaction_type):
            cursor.execute(
                "UPDATE item SET quantity = quantity - %s WHERE item_id = %s",
                (quantity, item_id)
            )

        cursor.execute(
            """
            UPDATE transactions
            SET invoice_id=%s, item_id=%s, staff_id=%s,
                transaction_type=%s, quantity=%s, remarks=%s
            WHERE transaction_id=%s
            """,
            (invoice_id, item_id, staff_id, transaction_type, quantity, remarks, transaction_id)
        )

        conn.commit()

        from models.transaction_model import notify_transaction_change
        notify_transaction_change()

        return True, None

    except Exception as e:
        if conn:
            conn.rollback()
        return False, str(e)

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def delete_transaction(transaction_id):
    if not transaction_id or transaction_id <= 0:
        return False, "Invalid transaction_id"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM transactions WHERE transaction_id = %s",
            (transaction_id,)
        )
        deleted_row = cursor.fetchone()
        if not deleted_row:
            return False, "Transaction not found"

        from utils.undo_manager import store_deleted_transaction
        store_deleted_transaction(deleted_row)

        item_id = deleted_row["item_id"]
        qty = deleted_row["quantity"]
        tx_type = deleted_row["transaction_type"]

        # Reverse the stock effect of the deleted transaction
        if increases_stock(tx_type):
            # Reverse STOCK_IN or RETURN (decrease stock)
            cursor.execute(
                "UPDATE item SET quantity = quantity - %s WHERE item_id = %s",
                (qty, item_id)
            )
        elif decreases_stock(tx_type):
            # Reverse STOCK_OUT, DAMAGED, or EXPIRED (increase stock)
            cursor.execute(
                "UPDATE item SET quantity = quantity + %s WHERE item_id = %s",
                (qty, item_id)
            )

        cursor.execute(
            "DELETE FROM transactions WHERE transaction_id = %s",
            (transaction_id,)
        )

        conn.commit()

        from models.transaction_model import notify_transaction_change
        notify_transaction_change()

        return True, None

    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        return False, str(e)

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

def notify_transaction_change():
    try:
        from views.orders_view import OrdersView
        from views.inventory_view import InventoryView
        from views.dashboard_view import DashboardView
        from views.reports_view import ReportsView

        if OrdersView._instance and OrdersView._instance.isVisible():
            if hasattr(OrdersView._instance, "refresh_orders_table"):
                OrdersView._instance.refresh_orders_table()

        if InventoryView._instance and InventoryView._instance.isVisible():
            if hasattr(InventoryView._instance, "refresh_inventory_table"):
                InventoryView._instance.refresh_inventory_table()

        if ReportsView._instance and ReportsView._instance.isVisible():
            if hasattr(ReportsView._instance, "refresh_reports"):
                ReportsView._instance.refresh_reports()

        if DashboardView._instance and DashboardView._instance.isVisible():
            if hasattr(DashboardView._instance, "refresh_dashboard_kpis"):
                DashboardView._instance.refresh_dashboard_kpis()
            if hasattr(DashboardView._instance, "refresh_inventory_overview"):
                DashboardView._instance.refresh_inventory_overview()
            if hasattr(DashboardView._instance, "refresh_recent_transactions"):
                DashboardView._instance.refresh_recent_transactions()

        from views.audit_log_view import AuditLogView
        if AuditLogView._instance and AuditLogView._instance.isVisible():
            if hasattr(AuditLogView._instance, "refresh_audit_log"):
                AuditLogView._instance.refresh_audit_log()

    except Exception:
        pass
