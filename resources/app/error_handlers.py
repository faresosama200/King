# ===== معالجات الأخطاء الشاملة =====
"""
ملف معالجة الأخطاء الموحد للتطبيق
يوفر معالجة احترافية لجميع أنواع الأخطاء المحتملة
"""

import logging
from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from werkzeug.exceptions import HTTPException
import traceback

logger = logging.getLogger(__name__)

class AppException(Exception):
    """الفئة الأساسية لاستثناءات التطبيق"""
    def __init__(self, message, status_code=400, error_code=None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.error_code = error_code

class ValidationError(AppException):
    """خطأ في التحقق من البيانات"""
    def __init__(self, message, field=None):
        super().__init__(message, 400, "VALIDATION_ERROR")
        self.field = field

class ResourceNotFoundError(AppException):
    """المورد غير موجود"""
    def __init__(self, resource_type, resource_id=None):
        message = f"{resource_type} غير موجود"
        if resource_id:
            message += f" (ID: {resource_id})"
        super().__init__(message, 404, "NOT_FOUND")

class DatabaseError(AppException):
    """خطأ في قاعدة البيانات"""
    def __init__(self, message, original_error=None):
        super().__init__(f"خطأ في قاعدة البيانات: {message}", 500, "DATABASE_ERROR")
        self.original_error = original_error

class AuthorizationError(AppException):
    """خطأ في التفويض"""
    def __init__(self, message="ليس لديك صلاحية للقيام بهذا الإجراء"):
        super().__init__(message, 403, "FORBIDDEN")

def register_error_handlers(app):
    """تسجيل معالجات الأخطاء في التطبيق"""
    
    @app.errorhandler(AppException)
    def handle_app_exception(error):
        """معالج الأخطاء المخصصة"""
        logger.error(f"خطأ في التطبيق: {error.message} (Code: {error.error_code})")
        response = {
            'success': False,
            'message': error.message,
            'error_code': error.error_code
        }
        return jsonify(response), error.status_code
    
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        """معالج أخطاء التحقق"""
        logger.warning(f"خطأ تحقق: {error.message} (Field: {error.field})")
        response = {
            'success': False,
            'message': error.message,
            'error_code': 'VALIDATION_ERROR',
            'field': error.field
        }
        return jsonify(response), 400
    
    @app.errorhandler(ResourceNotFoundError)
    def handle_not_found(error):
        """معالج خطأ عدم العثور على المورد"""
        logger.warning(f"مورد غير موجود: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': 'NOT_FOUND'
        }
        return jsonify(response), 404
    
    @app.errorhandler(DatabaseError)
    def handle_database_error(error):
        """معالج أخطاء قاعدة البيانات"""
        logger.error(f"خطأ في قاعدة البيانات: {error.message}")
        if error.original_error:
            logger.error(f"التفاصيل: {str(error.original_error)}")
        response = {
            'success': False,
            'message': 'حدث خطأ في معالجة طلبك. يرجى المحاولة لاحقاً.',
            'error_code': 'DATABASE_ERROR'
        }
        return jsonify(response), 500
    
    @app.errorhandler(AuthorizationError)
    def handle_authorization_error(error):
        """معالج خطأ التفويض"""
        logger.warning(f"محاولة وصول غير مصرح بها: {error.message}")
        response = {
            'success': False,
            'message': error.message,
            'error_code': 'FORBIDDEN'
        }
        return jsonify(response), 403
    
    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(error):
        """معالج أخطاء SQLAlchemy"""
        logger.error(f"خطأ في قاعدة البيانات: {str(error)}")
        
        # معالجة خطأ التكامل (انتهاك المفتاح الأجنبي، إلخ)
        if isinstance(error, IntegrityError):
            message = "البيانات المدخلة تتعارض مع البيانات الموجودة"
            error_code = "INTEGRITY_ERROR"
        else:
            message = "حدث خطأ في معالجة البيانات"
            error_code = "DATABASE_ERROR"
        
        response = {
            'success': False,
            'message': message,
            'error_code': error_code
        }
        return jsonify(response), 500
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """معالج أخطاء HTTP"""
        logger.warning(f"خطأ HTTP {error.code}: {error.description}")
        response = {
            'success': False,
            'message': error.description or 'حدث خطأ في الطلب',
            'error_code': f'HTTP_{error.code}'
        }
        return jsonify(response), error.code
    
    @app.errorhandler(404)
    def handle_not_found_error(error):
        """معالج خطأ 404"""
        response = {
            'success': False,
            'message': 'الموارد المطلوبة غير موجودة',
            'error_code': 'NOT_FOUND'
        }
        return jsonify(response), 404
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """معالج خطأ 500 (الخطأ الداخلي)"""
        logger.error(f"خطأ داخلي: {str(error)}")
        logger.error(traceback.format_exc())
        response = {
            'success': False,
            'message': 'حدث خطأ في الخادم. يرجى المحاولة لاحقاً.',
            'error_code': 'INTERNAL_SERVER_ERROR'
        }
        return jsonify(response), 500
    
    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        """معالج الأخطاء العامة"""
        logger.error(f"خطأ غير متوقع: {str(error)}")
        logger.error(traceback.format_exc())
        response = {
            'success': False,
            'message': 'حدث خطأ غير متوقع. يرجى المحاولة لاحقاً.',
            'error_code': 'UNKNOWN_ERROR'
        }
        return jsonify(response), 500

def validate_request_data(data, required_fields):
    """التحقق من بيانات الطلب"""
    if not data:
        raise ValidationError("لم يتم توفير بيانات الطلب")
    
    missing_fields = [field for field in required_fields if field not in data or data[field] is None]
    if missing_fields:
        raise ValidationError(f"الحقول المفقودة: {', '.join(missing_fields)}")
    
    return True

def validate_positive_number(value, field_name):
    """التحقق من أن القيمة رقم موجب"""
    try:
        num = float(value)
        if num < 0:
            raise ValidationError(f"{field_name} يجب أن يكون رقماً موجباً", field=field_name)
        return num
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} يجب أن يكون رقماً صحيحاً", field=field_name)

def validate_email(email):
    """التحقق من صيغة البريد الإلكتروني"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError("صيغة البريد الإلكتروني غير صحيحة", field="email")
    return email

def validate_phone(phone):
    """التحقق من صيغة رقم الهاتف"""
    import re
    # نموذج بسيط: أرقام و أحرف خاصة فقط
    pattern = r'^[\d\s\-\+\(\)]{7,}$'
    if not re.match(pattern, phone):
        raise ValidationError("صيغة رقم الهاتف غير صحيحة", field="phone")
    return phone
