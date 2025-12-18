from models.db import get_connection
from datetime import datetime

_kpi_cache = None
_kpi_cache_timestamp = None

def _add_months(year: int, month: int, delta: int):
    total = year * 12 + (month - 1) + delta
    new_year = total // 12
    new_month = (total % 12) + 1
    return new_year, new_month

def get_dashboard_kpis():
    global _kpi_cache

    if _kpi_cache is not None:
        return True, _kpi_cache

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return True, {'total_items': 0, 'total_orders': 0, 'total_stock_in': 0, 'total_stock_out': 0}

        conn = result
        cursor = conn.cursor(dictionary=True)
        stats = {}

        cursor.execute("SELECT COUNT(*) AS count FROM item")
        stats['total_items'] = int(cursor.fetchone()['count'])

        cursor.execute("SELECT COUNT(*) AS count FROM transactions")
        stats['total_orders'] = int(cursor.fetchone()['count'])

        cursor.execute("SELECT COALESCE(SUM(quantity),0) AS total FROM transactions WHERE transaction_type='STOCK_IN'")
        stats['total_stock_in'] = int(cursor.fetchone()['total'])

        cursor.execute("SELECT COALESCE(SUM(quantity),0) AS total FROM transactions WHERE transaction_type='STOCK_OUT'")
        stats['total_stock_out'] = int(cursor.fetchone()['total'])

        _kpi_cache = stats
        return True, stats

    except Exception:
        return True, {'total_items': 0, 'total_orders': 0, 'total_stock_in': 0, 'total_stock_out': 0}

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_monthly_transaction_history(months=6):
    if months < 1:
        months = 6
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return True, []
        conn = result
        if not conn.is_connected():
            return True, []
        cursor = conn.cursor(dictionary=True)
        now = datetime.now()
        history = []
        for i in range(months - 1, -1, -1):
            target_year, target_month = _add_months(now.year, now.month, -i)
            month_name = datetime(target_year, target_month, 1).strftime("%b %Y")
            try:
                sql = """
                    SELECT COUNT(*) AS count
                    FROM transactions
                    WHERE MONTH(transaction_date) = %s AND YEAR(transaction_date) = %s
                """
                cursor.execute(sql, (target_month, target_year))
                row = cursor.fetchone()
                count = int(row['count']) if row and 'count' in row else 0
                history.append({'month': month_name, 'count': count})
            except Exception as e:
                print(f"Error getting transactions for {month_name}: {e}")
                history.append({'month': month_name, 'count': 0})
        return True, history
    except Exception as e:
        print(f"Error in get_monthly_transaction_history: {e}")
        return True, []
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

def invalidate_kpi_cache():
    global _kpi_cache
    _kpi_cache = None

def get_monthly_transaction_counts(months=6):
    if months < 1:
        months = 6
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return True, []
        conn = result
        if not conn.is_connected():
            return True, []
        cursor = conn.cursor(dictionary=True)
        end_date = datetime.now()
        oldest_year, oldest_month = _add_months(end_date.year, end_date.month, -(months - 1))
        start_date = datetime(oldest_year, oldest_month, 1)
        after_year, after_month = _add_months(end_date.year, end_date.month, 1)
        end_bound = datetime(after_year, after_month, 1)
        try:
            sql = """
                SELECT DATE_FORMAT(transaction_date, '%%Y-%%m') AS month,
                       COUNT(*) AS total
                FROM transactions
                WHERE transaction_date >= %s
                  AND transaction_date < %s
                GROUP BY month
                ORDER BY month
            """
            cursor.execute(sql, (start_date, end_bound))
            results = cursor.fetchall()
            history_dict = {}
            for row in results:
                if row and 'month' in row and 'total' in row:
                    month_key = row['month']
                    total = int(row['total']) if row['total'] is not None else 0
                    history_dict[month_key] = total
            complete_history = []
            for i in range(months - 1, -1, -1):
                y, m = _add_months(end_date.year, end_date.month, -i)
                month_key = f"{y:04d}-{m:02d}"
                total = history_dict.get(month_key, 0)
                complete_history.append({'month': month_key, 'total': max(0, total)})
        except Exception as e:
            print(f"Error executing transaction count query: {e}")
            import traceback
            traceback.print_exc()
            complete_history = []
        return True, complete_history
    except Exception as e:
        print(f"Error in get_monthly_transaction_counts: {e}")
        import traceback
        traceback.print_exc()
        return True, []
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

def get_inventory_overview():
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return True, []
        conn = result
        if not conn.is_connected():
            return True, []
        cursor = conn.cursor(dictionary=True)
        try:
            sql = """
                SELECT
                    i.item_name,
                    i.quantity,
                    COALESCE(c.category_name, '') AS category,
                    COALESCE(s.supplier_name, '') AS supplier,
                    i.min_stock
                FROM item i
                LEFT JOIN category c ON i.category_id = c.category_id
                LEFT JOIN supplier s ON i.supplier_id = s.supplier_id
                ORDER BY i.item_name
            """
            cursor.execute(sql)
            results = cursor.fetchall()
            items = []
            for row in results:
                if row:
                    items.append({
                        'item_name': row.get('item_name', 'Unknown'),
                        'quantity': int(row.get('quantity', 0)) if row.get('quantity') is not None else 0,
                        'category': row.get('category', '') or '—',
                        'supplier': row.get('supplier', '') or '—',
                        'min_stock': int(row.get('min_stock', 0)) if row.get('min_stock') is not None else 0
                    })
            return True, items
        except Exception as e:
            print(f"Error executing inventory overview query: {e}")
            import traceback
            traceback.print_exc()
            return True, []
    except Exception as e:
        print(f"Error in get_inventory_overview: {e}")
        import traceback
        traceback.print_exc()
        return True, []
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

def get_recent_transactions(limit=5):
    """
    Get the most recent transactions for the dashboard.
    
    Args:
        limit: Number of transactions to return (default: 5)
    
    Returns:
        Tuple of (success: bool, transactions: list)
    """
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            print(f"[DASHBOARD] Failed to get connection: {result}")
            return False, []
        
        conn = result
        if not conn.is_connected():
            print("[DASHBOARD] Connection is not active")
            return False, []
        
        cursor = conn.cursor(dictionary=True)
        
        sql = """
            SELECT 
                t.transaction_date,
                i.item_name,
                t.transaction_type,
                t.quantity
            FROM transactions t
            LEFT JOIN item i ON t.item_id = i.item_id
            ORDER BY t.transaction_date DESC
            LIMIT %s
        """
        
        cursor.execute(sql, (limit,))
        results = cursor.fetchall()
        
        return True, results if results else []
        
    except Exception as e:
        print(f"[DASHBOARD] Error in get_recent_transactions: {e}")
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
