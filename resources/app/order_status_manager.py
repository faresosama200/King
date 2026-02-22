# ===== إدارة حالات الطلبات التلقائية =====
import logging
import json
from datetime import datetime, timedelta
from models import db, Order, SystemSettings
from flask import Flask

# إعداد التسجيل
logger = logging.getLogger(__name__)

# ===== تعريف مدة كل حالة (بالثواني) =====
STATUS_DURATIONS = {
    'pending': 3,           # قيد الانتظار - 3 ثواني
    'preparing': 600,       # قيد التحضير - 10 دقائق (600 ثانية)
    'ready': 3,             # جاهز - 3 ثواني
    'delivering': 300,      # جاري التوصيل - 5 دقائق (300 ثانية)
    'delivered': 1,         # تم التوصيل - 1 ثانية (ثم قفل)
}

# ===== ترتيب تسلسل الحالات =====
STATUS_SEQUENCE = ['pending', 'preparing', 'ready', 'delivering', 'delivered']

# ===== الترجمات العربية =====
STATUS_TRANSLATIONS = {
    'pending': 'قيد الانتظار',
    'preparing': 'قيد التحضير',
    'ready': 'جاهز',
    'delivering': 'جاري التوصيل',
    'delivered': 'تم التوصيل',
    'cancelled': 'ملغي'
}

def get_next_status(current_status):
    """الحصول على الحالة التالية في التسلسل"""
    try:
        current_index = STATUS_SEQUENCE.index(current_status)
        if current_index < len(STATUS_SEQUENCE) - 1:
            return STATUS_SEQUENCE[current_index + 1]
        return current_status  # الوصول للنهاية
    except ValueError:
        logger.warning(f"حالة غير معروفة: {current_status}")
        return current_status

def should_transition_status(order):
    """التحقق مما إذا كان يجب تغيير حالة الطلب"""
    if not order or not order.auto_status_enabled or order.is_locked:
        return False, None
    
    if order.status == 'cancelled' or order.status == 'delivered':
        return False, None
    
    # حساب المدة المنقضية منذ آخر تحديث للحالة
    time_since_update = (datetime.now() - order.status_updated_at).total_seconds()
    duration_needed = STATUS_DURATIONS.get(order.status, 0)
    
    if time_since_update >= duration_needed:
        return True, get_next_status(order.status)
    
    return False, None

def record_status_transition(order, old_status, new_status, reason="تغيير تلقائي"):
    """تسجيل تاريخ تغيير الحالة"""
    try:
        history = []
        if order.status_transition_history:
            try:
                history = json.loads(order.status_transition_history)
            except json.JSONDecodeError:
                history = []
        
        history.append({
            'timestamp': datetime.now().isoformat(),
            'from_status': old_status,
            'to_status': new_status,
            'status_ar': STATUS_TRANSLATIONS.get(new_status, new_status),
            'reason': reason
        })
        
        order.status_transition_history = json.dumps(history, ensure_ascii=False)
    except Exception as e:
        logger.error(f"خطأ في تسجيل تغيير الحالة: {e}")

def process_automatic_status_changes():
    """معالجة تغيير الحالات التلقائية لجميع الطلبات"""
    try:
        # جلب جميع الطلبات التي يمكن تغيير حالتها تلقائياً
        orders_to_process = Order.query.filter(
            Order.auto_status_enabled == True,
            Order.is_locked == False,
            Order.status.in_(['pending', 'preparing', 'ready', 'delivering'])
        ).all()
        
        processed_orders = []
        
        for order in orders_to_process:
            should_transition, next_status = should_transition_status(order)
            
            if should_transition and next_status:
                old_status = order.status
                order.status = next_status
                order.status_updated_at = datetime.now()
                
                # تسجيل التاريخ
                record_status_transition(order, old_status, next_status)
                
                # طباعة تلقائية عند الحالة قيد الانتظار
                if next_status == 'pending' and order.auto_print_enabled and not order.receipt_printed:
                    try:
                        from receipt_printer import auto_print_on_pending
                        print_result = auto_print_on_pending(order.id)
                        if print_result['success']:
                            logger.info(f"✓ تم طباعة فاتورة الطلب {order.order_number} تلقائياً")
                    except Exception as e:
                        logger.warning(f"⚠ لم يتمكن من الطباعة التلقائية: {e}")
                
                # إذا تم التوصيل، قفل الطلب
                if next_status == 'delivered':
                    order.is_locked = True
                    order.lock_reason = 'اكتمل الطلب - تم التوصيل'
                    order.completed_at = datetime.now()
                    
                    # إنشاء فاتورة تلقائية إذا لم تكن موجودة
                    if not order.invoice:
                        from models import Invoice
                        import uuid
                        
                        subtotal = order.total_amount - order.tax + order.discount
                        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
                        
                        invoice = Invoice(
                            invoice_number=invoice_number,
                            order_id=order.id,
                            subtotal=subtotal,
                            tax_amount=order.tax,
                            discount_amount=order.discount,
                            total_amount=order.total_amount,
                            issued_at=datetime.now()
                        )
                        db.session.add(invoice)
                
                processed_orders.append({
                    'order_id': order.id,
                    'order_number': order.order_number,
                    'old_status': old_status,
                    'new_status': next_status,
                    'new_status_ar': STATUS_TRANSLATIONS.get(next_status, next_status),
                    'is_locked': order.is_locked
                })
                
                logger.info(f"✓ تم تحديث الطلب {order.order_number}: {old_status} → {next_status}")
        
        if processed_orders:
            db.session.commit()
            logger.info(f"✓ تم معالجة {len(processed_orders)} طلب")
            return {
                'success': True,
                'processed_count': len(processed_orders),
                'orders': processed_orders
            }
        
        return {
            'success': True,
            'processed_count': 0,
            'orders': []
        }
        
    except Exception as e:
        logger.error(f"✗ خطأ في معالجة تغيير الحالات: {e}")
        db.session.rollback()
        return {
            'success': False,
            'error': str(e)
        }

def get_order_remaining_time(order):
    """حساب الوقت المتبقي قبل تغيير الحالة التالية"""
    if not order or order.is_locked:
        return None
    
    time_since_update = (datetime.now() - order.status_updated_at).total_seconds()
    duration_needed = STATUS_DURATIONS.get(order.status, 0)
    remaining_seconds = max(0, duration_needed - time_since_update)
    
    # تحويل إلى دقائق وثواني للعرض
    minutes = int(remaining_seconds // 60)
    seconds = int(remaining_seconds % 60)
    
    return {
        'total_seconds': remaining_seconds,
        'formatted': f"{minutes:02d}:{seconds:02d}",
        'minutes': minutes,
        'seconds': seconds,
        'percentage': int((time_since_update / duration_needed * 100)) if duration_needed > 0 else 100
    }

def get_order_status_info(order):
    """الحصول على معلومات الحالة الكاملة للطلب"""
    if not order:
        return None
    
    history = []
    try:
        if order.status_transition_history:
            history = json.loads(order.status_transition_history)
    except json.JSONDecodeError:
        history = []
    
    remaining_time = get_order_remaining_time(order)
    
    return {
        'order_id': order.id,
        'order_number': order.order_number,
        'status': order.status,
        'status_ar': STATUS_TRANSLATIONS.get(order.status, order.status),
        'is_locked': order.is_locked,
        'lock_reason': order.lock_reason,
        'auto_status_enabled': order.auto_status_enabled,
        'status_updated_at': order.status_updated_at.isoformat() if order.status_updated_at else None,
        'status_duration': STATUS_DURATIONS.get(order.status, 0),
        'remaining_time': remaining_time,
        'next_status': get_next_status(order.status) if not order.is_locked else None,
        'next_status_ar': STATUS_TRANSLATIONS.get(get_next_status(order.status)) if not order.is_locked else None,
        'transition_history': history
    }

def lock_order(order_id, reason="يدوي"):
    """قفل طلب وعدم السماح بتعديله"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return {'success': False, 'error': 'الطلب غير موجود'}
        
        if order.is_locked:
            return {'success': False, 'error': 'الطلب مقفل بالفعل'}
        
        order.is_locked = True
        order.lock_reason = reason
        order.completed_at = datetime.now()
        db.session.commit()
        
        logger.info(f"✓ تم قفل الطلب {order.order_number}: {reason}")
        return {
            'success': True,
            'message': 'تم قفل الطلب بنجاح',
            'order': get_order_status_info(order)
        }
    except Exception as e:
        logger.error(f"✗ خطأ في قفل الطلب: {e}")
        db.session.rollback()
        return {'success': False, 'error': str(e)}

def unlock_order(order_id):
    """فتح قفل الطلب (للاستخدام الإداري فقط)"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return {'success': False, 'error': 'الطلب غير موجود'}
        
        if not order.is_locked:
            return {'success': False, 'error': 'الطلب غير مقفل بالفعل'}
        
        order.is_locked = False
        order.lock_reason = None
        db.session.commit()
        
        logger.info(f"✓ تم فتح الطلب {order.order_number}")
        return {
            'success': True,
            'message': 'تم فتح الطلب بنجاح',
            'order': get_order_status_info(order)
        }
    except Exception as e:
        logger.error(f"✗ خطأ في فتح الطلب: {e}")
        db.session.rollback()
        return {'success': False, 'error': str(e)}

def toggle_auto_status(order_id, enabled=True):
    """تفعيل/تعطيل تغيير الحالة التلقائي"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return {'success': False, 'error': 'الطلب غير موجود'}
        
        order.auto_status_enabled = enabled
        db.session.commit()
        
        status_text = "تفعيل" if enabled else "تعطيل"
        logger.info(f"✓ تم {status_text} الحالة التلقائية للطلب {order.order_number}")
        
        return {
            'success': True,
            'message': f'تم {status_text} تغيير الحالة التلقائي',
            'order': get_order_status_info(order)
        }
    except Exception as e:
        logger.error(f"✗ خطأ في تغيير الحالة التلقائية: {e}")
        db.session.rollback()
        return {'success': False, 'error': str(e)}
