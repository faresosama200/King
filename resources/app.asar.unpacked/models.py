# ===== نموذج البيانات لنظام إدارة المطعم =====
import logging
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# إعداد التسجيل
logger = logging.getLogger(__name__)

# إنشاء كائن قاعدة البيانات
db = SQLAlchemy()

# ===== دالة مساعدة للتحقق من الصحة =====
def validate_phone(phone):
    """التحقق من صحة رقم الهاتف"""
    if not phone or len(phone) < 10:
        raise ValueError("رقم الهاتف غير صحيح")
    return phone

def validate_email(email):
    """التحقق من صحة البريد الإلكتروني"""
    if email and '@' not in email:
        raise ValueError("البريد الإلكتروني غير صحيح")
    return email

# ===== جدول الموظفين =====
class Employee(db.Model):
    """نموذج الموظف - يحتوي على بيانات الموظفين والعاملين بالمطعم"""
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # اسم الموظف
    phone = db.Column(db.String(20), unique=True, nullable=False)  # رقم الهاتف
    email = db.Column(db.String(100), unique=True)  # البريد الإلكتروني
    position = db.Column(db.String(50), nullable=False)  # الوظيفة: شيف، كاشير، سائق، عامل
    salary = db.Column(db.Float, nullable=False)  # الراتب الشهري
    hire_date = db.Column(db.DateTime, default=datetime.now)  # تاريخ التعيين
    is_active = db.Column(db.Boolean, default=True)  # هل الموظف نشط؟
    created_at = db.Column(db.DateTime, default=datetime.now)  # تاريخ الإنشاء
    
    # العلاقات مع جداول أخرى
    orders = db.relationship('Order', backref='employee', lazy=True)
    deliveries = db.relationship('Delivery', backref='driver', lazy=True)
    
    def __repr__(self):
        return f'<Employee {self.name}>'

# ===== جدول الفئات =====
class Category(db.Model):
    """نموذج الفئة - تصنيفات الأطباق والأصناف"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)  # اسم الفئة
    description = db.Column(db.Text)  # وصف الفئة
    icon = db.Column(db.Text)  # رمز الفئة - تم تغييره إلى Text للسماح بـ Unicode كامل
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    items = db.relationship('MenuItem', backref='category', lazy=True)
    
    def __repr__(self):
        return f'<Category {self.name}>'

# ===== جدول الأحجام =====
class Size(db.Model):
    """نموذج الحجم - الأحجام المتاحة (صغير، وسط، كبير)"""
    __tablename__ = 'sizes'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)  # صغير، وسط، كبير
    price_modifier = db.Column(db.Float, default=0)  # إضافة على السعر
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def __repr__(self):
        return f'<Size {self.name}>'

# ===== جدول عناصر القائمة =====
class MenuItem(db.Model):
    """نموذج صنف الطعام - الأطباق والأصناف المتوفرة"""
    __tablename__ = 'menu_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # اسم الصنف
    description = db.Column(db.Text)  # وصف الصنف
    price = db.Column(db.Float, nullable=False)  # السعر
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    is_available = db.Column(db.Boolean, default=True)  # هل الصنف متاح؟
    preparation_time = db.Column(db.Integer)  # وقت التحضير بالدقائق
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    order_items = db.relationship('OrderItem', backref='menu_item', lazy=True)
    
    def __repr__(self):
        return f'<MenuItem {self.name}>'

# ===== جدول المخزون =====
class InventoryItem(db.Model):
    """نموذج المخزون - إدارة كميات الأصناف والمواد الخام"""
    __tablename__ = 'inventory_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # اسم المادة
    quantity = db.Column(db.Float, nullable=False, default=0)  # الكمية الحالية
    unit = db.Column(db.String(20), nullable=False)  # وحدة القياس (كغ، لتر، عدد)
    minimum_level = db.Column(db.Float, default=5)  # الحد الأدنى للكمية
    category = db.Column(db.String(50), default='عام')  # الفئة
    price = db.Column(db.Float, default=0)  # سعر الوحدة
    last_updated = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    logs = db.relationship('InventoryLog', backref='inventory', lazy=True, cascade='all, delete-orphan')

# ===== جدول سجل المخزون =====
class InventoryLog(db.Model):
    """نموذج سجل المخزون - تتبع جميع التغييرات في المخزون"""
    __tablename__ = 'inventory_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # نوع الإجراء: ADD, REMOVE, ADJUST
    quantity_change = db.Column(db.Integer, nullable=False)  # قيمة التغيير
    reason = db.Column(db.String(200))  # سبب التغيير
    notes = db.Column(db.Text)  # ملاحظات إضافية
    created_at = db.Column(db.DateTime, default=datetime.now)

# ===== جدول الطاولات =====
class Table(db.Model):
    """نموذج الطاولة - طاولات المطعم"""
    __tablename__ = 'tables'
    
    id = db.Column(db.Integer, primary_key=True)
    table_number = db.Column(db.Integer, nullable=False, unique=True)  # رقم الطاولة
    capacity = db.Column(db.Integer, nullable=False)  # عدد الأشخاص
    is_available = db.Column(db.Boolean, default=True)  # هل الطاولة متاحة؟
    location = db.Column(db.String(50))  # موقع الطاولة
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    reservations = db.relationship('Reservation', backref='table', lazy=True)
    orders = db.relationship('Order', backref='table', lazy=True)

# ===== جدول الحجوزات =====
class Reservation(db.Model):
    """نموذج الحجز - حجوزات الطاولات"""
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)  # اسم العميل
    customer_phone = db.Column(db.String(20), nullable=False)  # هاتف العميل
    table_id = db.Column(db.Integer, db.ForeignKey('tables.id'), nullable=False)
    reservation_date = db.Column(db.DateTime, nullable=False)  # تاريخ ووقت الحجز
    number_of_guests = db.Column(db.Integer, nullable=False)  # عدد الضيوف
    status = db.Column(db.String(20), default='confirmed')  # حالة الحجز
    notes = db.Column(db.Text)  # ملاحظات إضافية
    created_at = db.Column(db.DateTime, default=datetime.now)

# ===== جدول الطلبات =====
class Order(db.Model):
    """نموذج الطلب - طلبات العملاء"""
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)  # رقم الطلب الفريد
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'))  # الموظف المسؤول
    table_id = db.Column(db.Integer, db.ForeignKey('tables.id'))  # رقم الطاولة
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'))  # العميل
    order_type = db.Column(db.String(20), nullable=False)  # نوع الطلب: dine_in, takeaway, delivery
    status = db.Column(db.String(20), default='pending')  # حالة الطلب
    total_amount = db.Column(db.Float, nullable=False, default=0)  # المبلغ الإجمالي
    discount = db.Column(db.Float, default=0)  # الخصم
    tax = db.Column(db.Float, nullable=False, default=0)  # الضريبة (15% افتراضياً)
    delivery_fee = db.Column(db.Float, default=0)  # رسوم التوصيل
    delivery_address = db.Column(db.Text)  # عنوان التوصيل
    delivery_phone = db.Column(db.String(20))  # رقم الهاتف للتوصيل
    notes = db.Column(db.Text)  # ملاحظات خاصة
    created_at = db.Column(db.DateTime, default=datetime.now)
    prepared_at = db.Column(db.DateTime)  # وقت الانتهاء من الإعداد
    collected_at = db.Column(db.DateTime)  # وقت استلام الأوردر (للكاشير)
    completed_at = db.Column(db.DateTime)  # تاريخ الإنجاز
    
    # ===== حقول تتبع الحالة التلقائية =====
    status_updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)  # آخر تحديث للحالة
    is_locked = db.Column(db.Boolean, default=False)  # هل الطلب مقفل (لا يمكن تعديله)؟
    lock_reason = db.Column(db.String(100))  # سبب القفل
    status_transition_history = db.Column(db.Text, default='[]')  # سجل تاريخ تغيير الحالات (JSON)
    auto_status_enabled = db.Column(db.Boolean, default=True)  # تفعيل تغيير الحالة التلقائي
    
    # ===== حقول طباعة الفواتير =====
    receipt_printed = db.Column(db.Boolean, default=False)  # هل تم طباعة الفاتورة؟
    receipt_printed_at = db.Column(db.DateTime)  # وقت طباعة الفاتورة
    auto_print_enabled = db.Column(db.Boolean, default=True)  # تفعيل الطباعة التلقائية
    
    # العلاقات
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    delivery = db.relationship('Delivery', backref='order', uselist=False)
    payment = db.relationship('Payment', backref='order', uselist=False, cascade='all, delete-orphan')
    invoice = db.relationship('Invoice', backref='order', uselist=False, cascade='all, delete-orphan')
    customer = db.relationship('Customer', backref='orders')

# ===== جدول عناصر الطلب =====
class OrderItem(db.Model):
    """نموذج عنصر الطلب - تفاصيل الأصناف في كل طلب"""
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)  # الكمية المطلوبة
    unit_price = db.Column(db.Float, nullable=False)  # السعر الواحد
    size_name = db.Column(db.String(50))  # اسم الحجم (صغير، وسط، كبير)
    size_price = db.Column(db.Float, default=0)  # سعر إضافي للحجم
    special_notes = db.Column(db.Text)  # ملاحظات خاصة عن الصنف
    is_prepared = db.Column(db.Boolean, default=False)  # هل تم التحضير؟
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    @property
    def total_price(self):
        """حساب السعر الإجمالي للعنصر = الكمية × (السعر + سعر الحجم)"""
        return self.quantity * (self.unit_price + (self.size_price or 0))

# ===== جدول الدفع =====
class Payment(db.Model):
    """نموذج الدفع - معلومات الدفع والمعاملات"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False, unique=True)
    payment_method = db.Column(db.String(20), nullable=False)  # طريقة الدفع: cash, card, online
    amount = db.Column(db.Float, nullable=False)  # المبلغ
    status = db.Column(db.String(20), default='pending')  # حالة الدفع
    transaction_id = db.Column(db.String(100), unique=True)  # رقم المعاملة
    created_at = db.Column(db.DateTime, default=datetime.now)
    completed_at = db.Column(db.DateTime)  # وقت إتمام الدفع

# ===== جدول الفواتير =====
class Invoice(db.Model):
    """نموذج الفاتورة - فواتير الطلبات"""
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False, unique=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)  # رقم الفاتورة
    subtotal = db.Column(db.Float, nullable=False)  # المبلغ قبل الضريبة والخصم
    tax_amount = db.Column(db.Float, nullable=False)  # مبلغ الضريبة
    discount_amount = db.Column(db.Float, nullable=False)  # مبلغ الخصم
    total_amount = db.Column(db.Float, nullable=False)  # المبلغ الإجمالي النهائي
    issued_at = db.Column(db.DateTime, default=datetime.now)  # تاريخ الإصدار
    notes = db.Column(db.Text)  # ملاحظات

# ===== جدول التوصيل =====
class Delivery(db.Model):
    """نموذج التوصيل - عمليات التوصيل إلى المنازل"""
    __tablename__ = 'deliveries'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False, unique=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)  # السائق
    customer_name = db.Column(db.String(100), nullable=False)  # اسم العميل
    customer_phone = db.Column(db.String(20), nullable=False)  # هاتف العميل
    delivery_address = db.Column(db.Text, nullable=False)  # عنوان التوصيل
    delivery_fee = db.Column(db.Float, default=0)  # رسوم التوصيل
    status = db.Column(db.String(20), default='pending')  # حالة التوصيل
    estimated_delivery_time = db.Column(db.Integer)  # الوقت المتوقع بالدقائق
    actual_delivery_time = db.Column(db.DateTime)  # الوقت الفعلي للتوصيل
    notes = db.Column(db.Text)  # ملاحظات
    created_at = db.Column(db.DateTime, default=datetime.now)

# ===== جدول العملاء =====
class Customer(db.Model):
    """نموذج العميل - بيانات العملاء"""
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # اسم العميل
    phone = db.Column(db.String(20), unique=True, nullable=False)  # رقم الهاتف
    email = db.Column(db.String(100), unique=True)  # البريد الإلكتروني
    address = db.Column(db.Text)  # العنوان
    total_spent = db.Column(db.Float, default=0)  # إجمالي ما أنفقه
    is_vip = db.Column(db.Boolean, default=False)  # هل العميل VIP؟
    created_at = db.Column(db.DateTime, default=datetime.now)

# ===== جدول إعدادات النظام =====
class SystemSettings(db.Model):
    """نموذج إعدادات النظام - الإعدادات العامة للمطعم"""
    __tablename__ = 'system_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    restaurant_name = db.Column(db.String(100), default='مطعمنا')  # اسم المطعم
    restaurant_phone = db.Column(db.String(20))  # هاتف المطعم
    restaurant_address = db.Column(db.Text)  # عنوان المطعم
    tax_rate = db.Column(db.Float, default=0.15)  # نسبة الضريبة (15%)
    default_delivery_fee = db.Column(db.Float, default=10)  # رسم التوصيل الافتراضي
    sound_enabled = db.Column(db.Boolean, default=True)  # تفعيل الأصوات
    notification_enabled = db.Column(db.Boolean, default=True)  # تفعيل التنبيهات
    printer_connected = db.Column(db.Boolean, default=False)  # هل الطابعة متصلة؟
    internet_status = db.Column(db.String(20), default='online')  # حالة الإنترنت
    last_backup = db.Column(db.DateTime)  # آخر نسخة احتياطية
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
