# ===== إضافات احترافية للنظام =====
from models import db, Order, Employee, MenuItem, InventoryItem
from datetime import datetime, timedelta
from sqlalchemy import func

def get_sales_analytics(days=7):
    """تحليلات المبيعات لآخر X يوم"""
    start_date = datetime.now() - timedelta(days=days)
    
    orders = Order.query.filter(Order.created_at >= start_date).all()
    
    total_sales = sum(o.total_amount for o in orders)
    total_orders = len(orders)
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0
    
    # تحليل يومي
    daily_sales = {}
    for order in orders:
        date_key = order.created_at.strftime('%Y-%m-%d')
        if date_key not in daily_sales:
            daily_sales[date_key] = {'orders': 0, 'revenue': 0}
        daily_sales[date_key]['orders'] += 1
        daily_sales[date_key]['revenue'] += order.total_amount
    
    return {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'average_order_value': avg_order_value,
        'daily_breakdown': daily_sales
    }

def get_top_selling_items(limit=10):
    """أكثر الأصناف مبيعاً"""
    from models import OrderItem
    
    try:
        top_items = db.session.query(
            MenuItem.name,
            func.sum(OrderItem.quantity).label('total_quantity'),
            func.sum(OrderItem.subtotal).label('total_revenue')
        ).join(OrderItem, MenuItem.id == OrderItem.menu_item_id
        ).group_by(MenuItem.id, MenuItem.name
        ).order_by(func.sum(OrderItem.quantity).desc()
        ).limit(limit).all()
        
        return [
            {
                'name': item[0],
                'quantity': int(item[1]) if item[1] else 0,
                'revenue': float(item[2]) if item[2] else 0.0
            }
            for item in top_items
        ]
    except Exception as e:
        print(f"خطأ في get_top_selling_items: {str(e)}")
        return []

def get_employee_performance():
    """أداء الموظفين"""
    employees = Employee.query.filter_by(is_active=True).all()
    
    performance = []
    for emp in employees:
        orders_count = len(emp.orders)
        total_revenue = sum(o.total_amount for o in emp.orders)
        
        performance.append({
            'employee_name': emp.name,
            'position': emp.position,
            'orders_handled': orders_count,
            'total_revenue': total_revenue,
            'average_per_order': total_revenue / orders_count if orders_count > 0 else 0
        })
    
    return sorted(performance, key=lambda x: x['total_revenue'], reverse=True)

def predict_stock_needs():
    """تنبؤ باحتياجات المخزون"""
    items = InventoryItem.query.all()
    predictions = []
    
    for item in items:
        # حساب متوسط الاستهلاك اليومي
        logs = item.logs[-30:]  # آخر 30 سجل
        if logs:
            total_consumed = sum(abs(log.quantity_change) for log in logs if log.quantity_change < 0)
            days_count = len(set(log.created_at.date() for log in logs))
            daily_avg = total_consumed / days_count if days_count > 0 else 0
            
            # حساب الأيام المتبقية
            days_remaining = item.quantity / daily_avg if daily_avg > 0 else 999
            
            predictions.append({
                'item_name': item.name,
                'current_quantity': item.quantity,
                'daily_consumption': daily_avg,
                'days_remaining': days_remaining,
                'needs_reorder': days_remaining < 7  # إعادة طلب إذا أقل من 7 أيام
            })
    
    return predictions

def generate_financial_report(start_date, end_date):
    """تقرير مالي شامل"""
    orders = Order.query.filter(
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).all()
    
    total_revenue = sum(o.total_amount for o in orders)
    total_tax = sum(o.tax for o in orders)
    total_discount = sum(o.discount for o in orders)
    
    # تحليل حسب نوع الطلب
    order_types = {}
    for order in orders:
        if order.order_type not in order_types:
            order_types[order.order_type] = {'count': 0, 'revenue': 0}
        order_types[order.order_type]['count'] += 1
        order_types[order.order_type]['revenue'] += order.total_amount
    
    # تحليل حسب الحالة
    order_statuses = {}
    for order in orders:
        if order.status not in order_statuses:
            order_statuses[order.status] = 0
        order_statuses[order.status] += 1
    
    return {
        'period': {
            'start': start_date.isoformat(),
            'end': end_date.isoformat()
        },
        'summary': {
            'total_orders': len(orders),
            'total_revenue': total_revenue,
            'total_tax': total_tax,
            'total_discount': total_discount,
            'net_revenue': total_revenue - total_discount
        },
        'by_type': order_types,
        'by_status': order_statuses
    }

def check_system_health():
    """فحص صحة النظام"""
    from sqlalchemy import inspect
    
    health = {
        'database': 'healthy',
        'tables': [],
        'warnings': []
    }
    
    try:
        # فحص الجداول
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        health['tables'] = tables
        
        # فحص المخزون المنخفض
        low_stock = InventoryItem.query.filter(
            InventoryItem.quantity <= InventoryItem.reorder_level
        ).all()
        
        if low_stock:
            health['warnings'].append({
                'type': 'low_stock',
                'message': f'{len(low_stock)} مادة تحتاج إعادة طلب',
                'items': [item.name for item in low_stock]
            })
        
        # فحص الطلبات المعلقة لفترة طويلة
        old_pending = Order.query.filter(
            Order.status == 'pending',
            Order.created_at < datetime.now() - timedelta(hours=2)
        ).all()
        
        if old_pending:
            health['warnings'].append({
                'type': 'old_pending_orders',
                'message': f'{len(old_pending)} طلب معلق لأكثر من ساعتين',
                'orders': [o.order_number for o in old_pending]
            })
        
        # فحص الموظفين غير النشطين
        inactive_employees = Employee.query.filter_by(is_active=False).count()
        if inactive_employees > 0:
            health['warnings'].append({
                'type': 'inactive_employees',
                'message': f'{inactive_employees} موظف غير نشط'
            })
        
    except Exception as e:
        health['database'] = 'error'
        health['error'] = str(e)
    
    return health
