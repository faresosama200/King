# ===== التحقق من البيانات (Validation) =====
"""
ملف التحقق من صيغة البيانات والقيم المدخلة
يوفر دوال للتحقق من جودة البيانات قبل معالجتها
"""

import re
from error_handlers import ValidationError

class DataValidator:
    """فئة شاملة للتحقق من صحة البيانات"""
    
    @staticmethod
    def validate_string(value, field_name, min_length=1, max_length=255):
        """التحقق من صيغة النص"""
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} يجب أن يكون نصاً", field=field_name)
        
        if len(value.strip()) < min_length:
            raise ValidationError(
                f"{field_name} يجب أن يكون على الأقل {min_length} حرف",
                field=field_name
            )
        
        if len(value) > max_length:
            raise ValidationError(
                f"{field_name} لا يجب أن يتجاوز {max_length} حرف",
                field=field_name
            )
        
        return value.strip()
    
    @staticmethod
    def validate_email(email):
        """التحقق من صيغة البريد الإلكتروني"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValidationError("صيغة البريد الإلكتروني غير صحيحة", field="email")
        return email.lower()
    
    @staticmethod
    def validate_phone(phone):
        """التحقق من صيغة رقم الهاتف"""
        # إزالة المسافات والشرطات
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        # التحقق من أن الرقم يحتوي على أرقام فقط وبطول معقول
        if not re.match(r'^\+?\d{7,20}$', cleaned):
            raise ValidationError("صيغة رقم الهاتف غير صحيحة", field="phone")
        return phone
    
    @staticmethod
    def validate_number(value, field_name, min_value=None, max_value=None):
        """التحقق من الأرقام"""
        try:
            num = float(value)
        except (TypeError, ValueError):
            raise ValidationError(f"{field_name} يجب أن يكون رقماً صحيحاً", field=field_name)
        
        if min_value is not None and num < min_value:
            raise ValidationError(
                f"{field_name} يجب أن يكون على الأقل {min_value}",
                field=field_name
            )
        
        if max_value is not None and num > max_value:
            raise ValidationError(
                f"{field_name} لا يجب أن يتجاوز {max_value}",
                field=field_name
            )
        
        return num
    
    @staticmethod
    def validate_positive_number(value, field_name):
        """التحقق من الأرقام الموجبة"""
        return DataValidator.validate_number(value, field_name, min_value=0)
    
    @staticmethod
    def validate_integer(value, field_name, min_value=None, max_value=None):
        """التحقق من الأرقام الصحيحة"""
        try:
            num = int(value)
        except (TypeError, ValueError):
            raise ValidationError(f"{field_name} يجب أن يكون رقماً صحيحاً", field=field_name)
        
        if min_value is not None and num < min_value:
            raise ValidationError(
                f"{field_name} يجب أن يكون على الأقل {min_value}",
                field=field_name
            )
        
        if max_value is not None and num > max_value:
            raise ValidationError(
                f"{field_name} لا يجب أن يتجاوز {max_value}",
                field=field_name
            )
        
        return num
    
    @staticmethod
    def validate_boolean(value, field_name):
        """التحقق من القيم المنطقية"""
        if isinstance(value, bool):
            return value
        if isinstance(value, str) and value.lower() in ['true', 'yes', '1']:
            return True
        if isinstance(value, str) and value.lower() in ['false', 'no', '0']:
            return False
        raise ValidationError(f"{field_name} يجب أن تكون قيمة منطقية (true/false)", field=field_name)
    
    @staticmethod
    def validate_choice(value, field_name, choices):
        """التحقق من أن القيمة ضمن الخيارات المسموحة"""
        if value not in choices:
            raise ValidationError(
                f"{field_name} يجب أن تكون أحد: {', '.join(str(c) for c in choices)}",
                field=field_name
            )
        return value
    
    @staticmethod
    def validate_array(value, field_name, item_type=None, min_length=0):
        """التحقق من المصفوفات"""
        if not isinstance(value, list):
            raise ValidationError(f"{field_name} يجب أن تكون قائمة", field=field_name)
        
        if len(value) < min_length:
            raise ValidationError(
                f"{field_name} يجب أن تحتوي على الأقل {min_length} عناصر",
                field=field_name
            )
        
        if item_type is not None:
            for i, item in enumerate(value):
                if not isinstance(item, item_type):
                    raise ValidationError(
                        f"العنصر {i} في {field_name} له نوع خاطئ",
                        field=field_name
                    )
        
        return value
    
    @staticmethod
    def validate_order_status(status):
        """التحقق من حالة الطلب"""
        valid_statuses = ['pending', 'confirmed', 'preparing', 'ready', 'collecting', 'delivered', 'cancelled']
        return DataValidator.validate_choice(status, 'status', valid_statuses)
    
    @staticmethod
    def validate_order_type(order_type):
        """التحقق من نوع الطلب"""
        valid_types = ['dine_in', 'takeaway', 'delivery']
        return DataValidator.validate_choice(order_type, 'order_type', valid_types)
    
    @staticmethod
    def validate_payment_method(method):
        """التحقق من طريقة الدفع"""
        valid_methods = ['cash', 'card', 'cheque', 'bank_transfer', 'other']
        return DataValidator.validate_choice(method, 'payment_method', valid_methods)
    
    @staticmethod
    def validate_order_data(data):
        """التحقق من بيانات الطلب الكاملة"""
        if 'order_type' in data:
            DataValidator.validate_order_type(data['order_type'])
        
        if 'status' in data:
            DataValidator.validate_order_status(data['status'])
        
        if 'total_amount' in data:
            DataValidator.validate_positive_number(data['total_amount'], 'total_amount')
        
        if 'discount' in data:
            DataValidator.validate_positive_number(data['discount'], 'discount')
        
        if 'tax' in data:
            DataValidator.validate_positive_number(data['tax'], 'tax')
        
        if 'delivery_fee' in data and data['delivery_fee']:
            DataValidator.validate_positive_number(data['delivery_fee'], 'delivery_fee')
        
        if 'delivery_address' in data and data['delivery_address']:
            DataValidator.validate_string(data['delivery_address'], 'delivery_address', min_length=5)
        
        if 'delivery_phone' in data and data['delivery_phone']:
            DataValidator.validate_phone(data['delivery_phone'])
        
        return True
    
    @staticmethod
    def validate_menu_item_data(data):
        """التحقق من بيانات صنف القائمة"""
        if 'name' in data:
            DataValidator.validate_string(data['name'], 'name', min_length=2)
        
        if 'price' in data:
            DataValidator.validate_positive_number(data['price'], 'price')
        
        if 'cost' in data:
            DataValidator.validate_positive_number(data['cost'], 'cost')
        
        if 'description' in data and data['description']:
            DataValidator.validate_string(data['description'], 'description', max_length=500)
        
        if 'category_id' in data:
            DataValidator.validate_integer(data['category_id'], 'category_id', min_value=1)
        
        return True
    
    @staticmethod
    def validate_customer_data(data):
        """التحقق من بيانات العميل"""
        if 'name' in data:
            DataValidator.validate_string(data['name'], 'name', min_length=2)
        
        if 'email' in data and data['email']:
            DataValidator.validate_email(data['email'])
        
        if 'phone' in data:
            DataValidator.validate_phone(data['phone'])
        
        if 'address' in data and data['address']:
            DataValidator.validate_string(data['address'], 'address', min_length=5)
        
        return True

# دوال مساعدة للاستخدام المباشر
def validate_required_fields(data, fields):
    """التحقق من أن جميع الحقول المطلوبة موجودة"""
    missing = [f for f in fields if f not in data or data[f] is None]
    if missing:
        raise ValidationError(f"الحقول المطلوبة غير موجودة: {', '.join(missing)}")
    return True

def sanitize_input(value):
    """تنظيف البيانات المدخلة من الأحرف الخاصة"""
    if isinstance(value, str):
        return value.strip()
    return value
