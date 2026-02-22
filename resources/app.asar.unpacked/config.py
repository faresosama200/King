# ===== إعدادات التطبيق =====

# الإعدادات الأساسية للمطعم
RESTAURANT_CONFIG = {
    'name': 'مطعم المغربي',
    'phone': '01500333447',
    'address': 'القاهرة، جمهورية مصر العربية',
    'email': 'info@restaurant.com',
    'currency': 'جنيه مصري',
    'currency_symbol': 'ج.م',
    'tax_rate': 0.15,  # 15% ضريبة
    'default_delivery_fee': 10,
}

# إعدادات قاعدة البيانات
DATABASE_CONFIG = {
    'sqlite': 'sqlite:///restaurant.db',
    'mysql': 'mysql+pymysql://user:password@localhost/restaurant_db',
    'postgresql': 'postgresql://user:password@localhost/restaurant_db'
}

# إعدادات الصوت والإشعارات
AUDIO_CONFIG = {
    'notification_sound': True,  # تشغيل الأصوات
    'notification_alert': True,  # تفعيل التنبيهات
    'alert_volume': 0.5,
}

# إعدادات الطابعة
PRINTER_CONFIG = {
    'enabled': False,
    'model': 'Generic Printer',
    'port': 'LPT1',
    'paper_size': 'A4',
}

# معلومات مدير النظام
ADMIN_INFO = {
    'name': 'م.فارس اسامه',
    'email': 'admin@restaurant.com',
    'phone': '01500333447',
    'position': 'مدير تنفيذي',
    'avatar': '👨‍💼',
}

# إعدادات النظام
SYSTEM_CONFIG = {
    'debug_mode': True,
    'max_orders_per_page': 10,
    'session_timeout': 3600,  # بالثواني (ساعة)
    'backup_enabled': True,
    'backup_frequency': 'daily',  # يومي
}

# أنواع الوظائف
EMPLOYEE_POSITIONS = [
    'شيف',      # الطاهي الرئيسي
    'كاشير',    # عامل الدفع
    'سائق',     # سائق التوصيل
    'عامل',     # عامل مطعم
]

# الفئات الافتراضية
DEFAULT_CATEGORIES = [
    {'name': 'المقبلات', 'icon': '🥗'},
    {'name': 'الأطباق الرئيسية', 'icon': '🍽️'},
    {'name': 'المشروبات', 'icon': '🥤'},
    {'name': 'الحلويات', 'icon': '🍰'},
    {'name': 'السلطات', 'icon': '🥙'},
]

# الصيغ الحسابية
# ========================================
# الصيغة الأساسية للمبلغ الإجمالي:
# 
# المبلغ النهائي = (مجموع الأصناف + الضريبة - الخصم) + رسم التوصيل
# 
# حيث:
# - مجموع الأصناف = الكمية × السعر (لكل صنف)
# - الضريبة = مجموع الأصناف × نسبة الضريبة (15%)
# - الخصم = قيمة الخصم المدخلة (اختيارية)
# - رسم التوصيل = يُضاف فقط في حالة طلبات التوصيل
# 
# مثال:
# - الأصناف: شاورما (50) + عصير (15) = 65
# - الضريبة: 65 × 0.15 = 9.75
# - الخصم: 5
# - رسم التوصيل: 10
# - المبلغ النهائي: (65 + 9.75 - 5) + 10 = 79.75 ريال
# ========================================

# رموز الحالات
STATUS_SYMBOLS = {
    'pending': '⏳',
    'preparing': '👨‍🍳',
    'ready': '✅',
    'delivered': '🚚',
    'cancelled': '❌',
    'in_transit': '🚗',
}

# رسائل النظام
SYSTEM_MESSAGES = {
    'order_created': 'تم إنشاء الطلب بنجاح ✅',
    'order_updated': 'تم تحديث الطلب بنجاح ✅',
    'payment_confirmed': 'تم تأكيد الدفع ✅',
    'delivery_assigned': 'تم إسناد التوصيل للسائق ✅',
    'invoice_generated': 'تم توليد الفاتورة بنجاح ✅',
}

# أخطاء النظام
ERROR_MESSAGES = {
    'low_stock': '⚠️ المخزون ناقص للصنف: {item_name}',
    'payment_failed': '❌ فشل الدفع. حاول مجدداً',
    'server_error': '❌ خطأ في الخادم. حاول لاحقاً',
    'no_available_drivers': '⚠️ لا يوجد سائقين متاحين',
    'printer_not_connected': '⚠️ الطابعة غير متصلة',
}
