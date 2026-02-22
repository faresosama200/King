# ===== معالج الأخطاء الشامل لنظام إدارة الطلبات =====
import logging
import traceback
from flask import jsonify
from datetime import datetime

# إعداد التسجيل
logger = logging.getLogger(__name__)

# ===== فئات الأخطاء المخصصة =====
class OrderStatusError(Exception):
    """خطأ في إدارة حالات الطلبات"""
    pass

class OrderLockError(Exception):
    """خطأ في قفل الطلب"""
    pass

class OrderValidationError(Exception):
    """خطأ في التحقق من بيانات الطلب"""
    pass

class DatabaseError(Exception):
    """خطأ في قاعدة البيانات"""
    pass

class StatusTransitionError(Exception):
    """خطأ في تغيير الحالة"""
    pass

# ===== دالة تنسيق معلومات الخطأ =====
def format_error_info(error, error_type="unknown", context=None):
    """تنسيق معلومات الخطأ بشكل موحد"""
    error_info = {
        'timestamp': datetime.now().isoformat(),
        'error_type': error_type,
        'message': str(error),
        'trace': traceback.format_exc(),
        'context': context or {}
    }
    return error_info

# ===== معالج الأخطاء الرئيسي =====
def handle_order_error(error, error_type="general", context=None):
    """معالج الأخطاء الشامل للطلبات"""
    
    error_info = format_error_info(error, error_type, context)
    
    # تسجيل الخطأ
    log_error(error_info)
    
    # إرجاع استجابة خطأ موحدة
    return create_error_response(error_info)

# ===== دالة تسجيل الأخطاء =====
def log_error(error_info):
    """تسجيل الخطأ في ملف log"""
    try:
        logger.error(f"""
        ❌ خطأ حدث في النظام
        النوع: {error_info['error_type']}
        الرسالة: {error_info['message']}
        الوقت: {error_info['timestamp']}
        السياق: {error_info['context']}
        
        التتبع:
        {error_info['trace']}
        """)
    except Exception as e:
        logger.error(f"فشل تسجيل الخطأ: {str(e)}")

# ===== دالة إنشاء رد خطأ موحد =====
def create_error_response(error_info, status_code=500):
    """إنشاء استجابة خطأ موحدة"""
    return jsonify({
        'success': False,
        'error': {
            'type': error_info['error_type'],
            'message': error_info['message'],
            'timestamp': error_info['timestamp'],
            'code': status_code
        }
    }), status_code

# ===== معالج الأخطاء المخصصة =====

def handle_order_not_found(order_id):
    """معالج خطأ الطلب غير الموجود"""
    error = OrderValidationError(f'الطلب رقم {order_id} غير موجود')
    return handle_order_error(error, "ORDER_NOT_FOUND", {'order_id': order_id}), 404

def handle_order_locked(order_id, lock_reason=None):
    """معالج خطأ الطلب المقفل"""
    message = f'الطلب مقفل'
    if lock_reason:
        message += f' - السبب: {lock_reason}'
    
    error = OrderLockError(message)
    context = {'order_id': order_id, 'lock_reason': lock_reason}
    return handle_order_error(error, "ORDER_LOCKED", context), 403

def handle_invalid_status_transition(current_status, requested_status):
    """معالج خطأ تغيير حالة غير صحيح"""
    error = StatusTransitionError(
        f'لا يمكن تغيير الحالة من {current_status} إلى {requested_status}'
    )
    context = {'current_status': current_status, 'requested_status': requested_status}
    return handle_order_error(error, "INVALID_STATUS_TRANSITION", context), 400

def handle_database_error(error, operation="unknown"):
    """معالج خطأ قاعدة البيانات"""
    db_error = DatabaseError(f'خطأ في قاعدة البيانات أثناء {operation}')
    context = {'operation': operation, 'original_error': str(error)}
    return handle_order_error(db_error, "DATABASE_ERROR", context), 500

def handle_validation_error(message, field=None):
    """معالج خطأ التحقق من البيانات"""
    error = OrderValidationError(message)
    context = {'field': field} if field else {}
    return handle_order_error(error, "VALIDATION_ERROR", context), 400

def handle_permission_error(action="unknown"):
    """معالج خطأ الصلاحيات"""
    error = Exception(f'لا توجد صلاحيات كافية للقيام بـ {action}')
    return handle_order_error(error, "PERMISSION_ERROR", {'action': action}), 403

# ===== دالة تسجيل عمليات النظام =====
def log_system_operation(operation, details, status="SUCCESS"):
    """تسجيل عمليات النظام المهمة"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'operation': operation,
        'details': details,
        'status': status
    }
    
    if status == "SUCCESS":
        logger.info(f"✓ {operation}: {str(details)}")
    else:
        logger.warning(f"⚠ {operation}: {str(details)}")
    
    return log_entry

# ===== دالة التحقق من صحة البيانات =====
def validate_order_data(order_data):
    """التحقق من صحة بيانات الطلب"""
    errors = []
    
    # التحقق من الحقول المطلوبة
    required_fields = ['order_type', 'items']
    for field in required_fields:
        if field not in order_data or not order_data[field]:
            errors.append(f'الحقل "{field}" مطلوب')
    
    # التحقق من نوع الطلب
    if 'order_type' in order_data:
        valid_types = ['dine_in', 'takeaway', 'delivery']
        if order_data['order_type'] not in valid_types:
            errors.append(f'نوع طلب غير صحيح: {order_data["order_type"]}')
    
    # التحقق من الأصناف
    if 'items' in order_data and not isinstance(order_data['items'], (list, dict)):
        errors.append('الأصناف يجب أن تكون قائمة أو قاموس')
    
    # التحقق من المبلغ
    if 'total_amount' in order_data:
        try:
            amount = float(order_data['total_amount'])
            if amount < 0:
                errors.append('المبلغ الإجمالي لا يمكن أن يكون سالب')
        except (TypeError, ValueError):
            errors.append('المبلغ الإجمالي يجب أن يكون رقم')
    
    return errors

# ===== دالة التحقق من حالة الطلب =====
def validate_order_status(status):
    """التحقق من صحة حالة الطلب"""
    valid_statuses = ['pending', 'preparing', 'ready', 'delivering', 'delivered', 'cancelled']
    
    if status not in valid_statuses:
        return False, f'حالة غير صحيحة: {status}'
    
    return True, 'حالة صحيحة'

# ===== دالة معالجة الاستثناءات العامة =====
def register_error_handlers_extended(app):
    """تسجيل معالجات الأخطاء الموسعة"""
    
    @app.errorhandler(404)
    def handle_404(error):
        """معالج خطأ 404 - الصفحة غير موجودة"""
        return jsonify({
            'success': False,
            'error': {
                'type': 'NOT_FOUND',
                'message': 'الصفحة المطلوبة غير موجودة',
                'timestamp': datetime.now().isoformat()
            }
        }), 404
    
    @app.errorhandler(500)
    def handle_500(error):
        """معالج خطأ 500 - خطأ في الخادم"""
        logger.error(f"❌ خطأ داخلي في الخادم: {str(error)}")
        return jsonify({
            'success': False,
            'error': {
                'type': 'INTERNAL_SERVER_ERROR',
                'message': 'حدث خطأ داخلي في الخادم',
                'timestamp': datetime.now().isoformat()
            }
        }), 500
    
    @app.errorhandler(OrderStatusError)
    def handle_order_status_error(error):
        """معالج خطأ حالة الطلب المخصص"""
        return handle_order_error(error, "ORDER_STATUS_ERROR"), 400
    
    @app.errorhandler(OrderLockError)
    def handle_order_lock_error(error):
        """معالج خطأ قفل الطلب المخصص"""
        return handle_order_error(error, "ORDER_LOCK_ERROR"), 403
    
    @app.errorhandler(OrderValidationError)
    def handle_validation_error_handler(error):
        """معالج خطأ التحقق من البيانات المخصص"""
        return handle_order_error(error, "VALIDATION_ERROR"), 400
    
    @app.errorhandler(DatabaseError)
    def handle_database_error_handler(error):
        """معالج خطأ قاعدة البيانات المخصص"""
        return handle_order_error(error, "DATABASE_ERROR"), 500

# ===== دالة إنشاء تقرير الأخطاء =====
def generate_error_report(errors_list):
    """إنشاء تقرير الأخطاء"""
    report = {
        'timestamp': datetime.now().isoformat(),
        'total_errors': len(errors_list),
        'errors': errors_list,
        'summary': {
            'critical': len([e for e in errors_list if e.get('severity') == 'critical']),
            'warning': len([e for e in errors_list if e.get('severity') == 'warning']),
            'info': len([e for e in errors_list if e.get('severity') == 'info'])
        }
    }
    return report

# ===== Logging Decorators =====

def log_operation(operation_name):
    """ديكوريتور لتسجيل العمليات"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                logger.info(f"🔄 بدء عملية: {operation_name}")
                result = func(*args, **kwargs)
                logger.info(f"✓ اكتملت عملية: {operation_name}")
                return result
            except Exception as e:
                logger.error(f"❌ فشلت عملية {operation_name}: {str(e)}")
                raise
        return wrapper
    return decorator

def log_error_handler(func):
    """ديكوريتور للتعامل مع الأخطاء"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except OrderStatusError as e:
            return handle_order_error(e, "ORDER_STATUS_ERROR"), 400
        except OrderLockError as e:
            return handle_order_error(e, "ORDER_LOCK_ERROR"), 403
        except OrderValidationError as e:
            return handle_order_error(e, "VALIDATION_ERROR"), 400
        except DatabaseError as e:
            return handle_order_error(e, "DATABASE_ERROR"), 500
        except Exception as e:
            return handle_order_error(e, "UNKNOWN_ERROR"), 500
    return wrapper

# ===== وظائف التحقق من الصحة =====

def health_check():
    """فحص صحة النظام"""
    checks = {
        'timestamp': datetime.now().isoformat(),
        'database': 'unknown',
        'api': 'operational',
        'status': 'operational'
    }
    
    try:
        # التحقق من قاعدة البيانات
        from models import db, Order
        db.session.query(Order).first()
        checks['database'] = 'operational'
    except Exception as e:
        checks['database'] = f'error: {str(e)}'
        checks['status'] = 'degraded'
    
    return checks

# ===== System Monitoring =====

class SystemMonitor:
    """مراقب النظام"""
    
    def __init__(self):
        self.start_time = datetime.now()
        self.errors_count = 0
        self.operations_count = 0
    
    def log_operation(self):
        self.operations_count += 1
    
    def log_error(self):
        self.errors_count += 1
    
    def get_stats(self):
        uptime = (datetime.now() - self.start_time).total_seconds()
        return {
            'uptime_seconds': uptime,
            'total_operations': self.operations_count,
            'total_errors': self.errors_count,
            'error_rate': (self.errors_count / self.operations_count * 100) if self.operations_count > 0 else 0
        }

# إنشاء مثيل مراقب النظام
system_monitor = SystemMonitor()
