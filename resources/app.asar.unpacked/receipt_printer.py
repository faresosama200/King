# ===== نظام طباعة الفواتير التلقائي =====
import logging
from datetime import datetime
from models import db, Order, OrderItem, MenuItem

logger = logging.getLogger(__name__)

# ===== إعدادات الفاتورة =====
RECEIPT_CONFIG = {
    'restaurant_name': 'مطعم المغربي',
    'width': 80,  # mm - حجم الفاتورة الحقيقي
    'max_chars': 40,  # عدد الأحرف الأقصى في السطر
}

# ===== الترجمات والرسائل =====
RECEIPT_MESSAGES = {
    'welcome': 'شكراً لزيارتكم',
    'closing': 'بالهنا والشفا رئيك يهمنا 🎉',
    'thank_you': 'شكراً لكم',
    'date_time': 'التاريخ والوقت',
    'order_number': 'رقم الطلب',
    'items': 'الأصناف',
    'quantity': 'الكمية',
    'price': 'السعر',
    'subtotal': 'الإجمالي',
    'tax': 'الضريبة (15%)',
    'discount': 'الخصم',
    'total': 'المبلغ النهائي',
    'payment_method': 'طريقة الدفع',
    'cash': 'نقداً',
    'card': 'بطاقة',
    'online': 'أونلاين',
    'order_type': 'نوع الطلب',
    'dine_in': 'في المطعم',
    'takeaway': 'للحمل',
    'delivery': 'توصيل',
}

class ReceiptPrinter:
    """فئة طباعة الفواتير"""
    
    def __init__(self):
        self.width = RECEIPT_CONFIG['width']
        self.max_chars = RECEIPT_CONFIG['max_chars']
    
    def format_text(self, text, alignment='center', width=None):
        """تنسيق النص للفاتورة"""
        if width is None:
            width = self.max_chars
        
        if alignment == 'center':
            return text.center(width)
        elif alignment == 'right':
            return text.rjust(width)
        elif alignment == 'left':
            return text.ljust(width)
        else:
            return text
    
    def draw_line(self, char='-', width=None):
        """رسم خط فاصل"""
        if width is None:
            width = self.max_chars
        return char * width
    
    def generate_receipt_html(self, order):
        """إنشاء فاتورة HTML للطباعة"""
        try:
            order_data = self._prepare_order_data(order)
            
            html = f"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>فاتورة - {order.order_number}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Arial', 'Courier New', monospace;
            background: white;
            padding: 0;
            direction: rtl;
        }}
        
        .receipt-container {{
            width: 80mm;
            max-width: 100%;
            margin: auto;
            padding: 2mm;
            background: white;
            color: black;
            font-size: 12px;
            line-height: 1.4;
            direction: rtl;
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 3mm;
            border-bottom: 2px solid black;
            padding-bottom: 2mm;
        }}
        
        .restaurant-name {{
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 2mm;
        }}
        
        .restaurant-phone {{
            font-size: 10px;
            color: #333;
            margin-bottom: 1mm;
        }}
        
        .order-info {{
            font-size: 11px;
            margin-bottom: 2mm;
            text-align: center;
        }}
        
        .separator {{
            border-bottom: 1px dotted black;
            margin: 2mm 0;
        }}
        
        .items-header {{
            display: flex;
            justify-content: space-between;
            font-weight: bold;
            font-size: 11px;
            margin: 2mm 0 1mm 0;
        }}
        
        .item {{
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            margin: 1mm 0;
            line-height: 1.3;
        }}
        
        .item-name {{
            flex: 1;
            text-align: right;
            margin-left: 2mm;
        }}
        
        .item-qty {{
            width: 30px;
            text-align: center;
        }}
        
        .item-price {{
            width: 50px;
            text-align: left;
        }}
        
        .totals {{
            margin-top: 2mm;
            border-top: 1px dotted black;
            padding-top: 1mm;
        }}
        
        .total-line {{
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            margin: 1mm 0;
        }}
        
        .total-line.final {{
            font-size: 13px;
            font-weight: bold;
            border-top: 2px solid black;
            padding-top: 1mm;
            margin-top: 1mm;
        }}
        
        .footer {{
            text-align: center;
            margin-top: 3mm;
            border-top: 2px solid black;
            padding-top: 2mm;
            font-size: 11px;
        }}
        
        .closing-message {{
            font-weight: bold;
            color: #d4136a;
            margin: 2mm 0;
            font-size: 12px;
        }}
        
        .thank-you {{
            font-size: 10px;
            color: #666;
            margin-top: 1mm;
        }}
        
        .timestamp {{
            font-size: 9px;
            color: #999;
            margin-top: 1mm;
        }}
        
        @media print {{
            body {{
                margin: 0;
                padding: 0;
            }}
            .receipt-container {{
                width: 80mm;
                page-break-after: avoid;
            }}
        }}
    </style>
</head>
<body>
    <div class="receipt-container">
        <!-- Header -->
        <div class="header">
            <div class="restaurant-name">{RECEIPT_CONFIG['restaurant_name']}</div>
        </div>
        
        <!-- Order Info -->
        <div class="order-info">
            <div><strong>{RECEIPT_MESSAGES['order_number']}</strong></div>
            <div>{order.order_number}</div>
            <div style="font-size: 10px; margin-top: 1mm;">
                {RECEIPT_MESSAGES['order_type']}: {order_data['order_type_ar']}
            </div>
        </div>
        
        <div class="separator"></div>
        
        <!-- Items Header -->
        <div class="items-header">
            <div style="flex: 1; text-align: right;">الصنف</div>
            <div style="width: 30px; text-align: center;">الكمية</div>
            <div style="width: 50px; text-align: left;">السعر</div>
        </div>
        
        <div class="separator"></div>
        
        <!-- Items -->
        {self._generate_items_html(order_data['items'])}
        
        <div class="separator"></div>
        
        <!-- Totals -->
        <div class="totals">
            {self._generate_totals_html(order_data)}
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <div class="closing-message">
                ✨ {RECEIPT_MESSAGES['closing']} ✨
            </div>
            <div class="thank-you">
                {RECEIPT_MESSAGES['thank_you']}
            </div>
            <div class="timestamp">
                {order_data['print_time']}
            </div>
        </div>
    </div>
    
    <script>
        window.addEventListener('load', () => {{
            window.print();
        }});
    </script>
</body>
</html>
            """
            return html
        
        except Exception as e:
            logger.error(f"خطأ في إنشاء الفاتورة: {e}")
            raise
    
    def _prepare_order_data(self, order):
        """تحضير بيانات الطلب"""
        items_data = []
        subtotal = 0
        
        for item in order.items:
            item_total = item.unit_price * item.quantity
            items_data.append({
                'name': item.menu_item.name,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'total': item_total
            })
            subtotal += item_total
        
        # تحديد نوع الطلب بالعربية
        order_type_map = {
            'dine_in': RECEIPT_MESSAGES['dine_in'],
            'takeaway': RECEIPT_MESSAGES['takeaway'],
            'delivery': RECEIPT_MESSAGES['delivery']
        }
        
        return {
            'items': items_data,
            'subtotal': subtotal,
            'tax': order.tax,
            'discount': order.discount,
            'delivery_fee': order.delivery_fee if hasattr(order, 'delivery_fee') else 0,
            'order_type': order.order_type,
            'total': order.total_amount,
            'order_type_ar': order_type_map.get(order.order_type, order.order_type),
            'print_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _generate_items_html(self, items):
        """توليد HTML للأصناف"""
        html = ""
        for item in items:
            html += f"""
        <div class="item">
            <div class="item-name">{item['name']}</div>
            <div class="item-qty">{item['quantity']}</div>
            <div class="item-price">{item['total']:.2f} ج.م</div>
        </div>
            """
        return html
    
    def _generate_totals_html(self, order_data):
        """توليد HTML للإجماليات"""
        html = f"""
            <div class="total-line">
                <span>{RECEIPT_MESSAGES['subtotal']}</span>
                <span>{order_data['subtotal']:.2f} ج.م</span>
            </div>
        """
        
        # إضافة رسم التوصيل إذا كان الطلب توصيل
        if order_data['order_type'] == 'delivery' and order_data['delivery_fee'] > 0:
            html += f"""
            <div class="total-line">
                <span>رسوم التوصيل</span>
                <span>+{order_data['delivery_fee']:.2f} ج.م</span>
            </div>
            """
        
        if order_data['discount'] > 0:
            html += f"""
            <div class="total-line">
                <span>{RECEIPT_MESSAGES['discount']}</span>
                <span>-{order_data['discount']:.2f} ج.م</span>
            </div>
            """
        
        html += f"""
            <div class="total-line final">
                <span>{RECEIPT_MESSAGES['total']}</span>
                <span>{order_data['total']:.2f} ج.م</span>
            </div>
        """
        
        return html
    
    def generate_receipt_text(self, order):
        """إنشاء نص فاتورة بسيط (للطباعة المباشرة)"""
        try:
            order_data = self._prepare_order_data(order)
            
            receipt = []
            
            # الرأس
            receipt.append(self.format_text('=' * self.max_chars))
            receipt.append(self.format_text(RECEIPT_CONFIG['restaurant_name'], 'center'))
            receipt.append(self.format_text('-' * self.max_chars))
            
            # معلومات الطلب
            receipt.append(self.format_text(f"{RECEIPT_MESSAGES['order_number']}: {order.order_number}", 'center'))
            receipt.append(self.format_text(order_data['print_time'], 'center', width=self.max_chars))
            receipt.append(self.format_text(f"{RECEIPT_MESSAGES['order_type']}: {order_data['order_type_ar']}", 'center'))
            receipt.append(self.format_text('.' * self.max_chars))
            
            # رأس الأصناف
            header = f"{'الصنف':<25} {'الكمية':>5} {'السعر':>8}"
            receipt.append(header)
            receipt.append(self.draw_line('-', width=self.max_chars))
            
            # الأصناف
            for item in order_data['items']:
                item_line = f"{item['name']:<25} {item['quantity']:>5} {item['total']:>8.2f}"
                receipt.append(item_line)
            
            # الفاصل والإجماليات
            receipt.append(self.draw_line('-', width=self.max_chars))
            receipt.append(f"{'الإجمالي':<25} {order_data['subtotal']:>14.2f}")
            
            # إضافة رسم التوصيل إذا كان الطلب توصيل
            if order_data['order_type'] == 'delivery' and order_data.get('delivery_fee', 0) > 0:
                receipt.append(f"{'رسوم التوصيل':<25} {order_data['delivery_fee']:>14.2f}")
            
            if order_data['discount'] > 0:
                receipt.append(f"{'الخصم':<25} {-order_data['discount']:>14.2f}")
            
            receipt.append(self.draw_line('=', width=self.max_chars))
            receipt.append(f"{'المبلغ النهائي':<25} {order_data['total']:>14.2f}")
            receipt.append(self.draw_line('=', width=self.max_chars))
            
            # الرسالة النهائية
            receipt.append('')
            receipt.append(self.format_text('✨ بالهنا والشفا رئيك يهمنا ✨', 'center'))
            receipt.append(self.format_text('شكراً لكم', 'center'))
            receipt.append('')
            receipt.append(self.format_text('=' * self.max_chars))
            
            return '\n'.join(receipt)
        
        except Exception as e:
            logger.error(f"خطأ في إنشاء نص الفاتورة: {e}")
            raise

# إنشاء مثيل من طابعة الفواتير
receipt_printer = ReceiptPrinter()

# ===== دالة طباعة الفاتورة =====
def print_receipt_for_order(order_id):
    """طباعة فاتورة للطلب"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return {'success': False, 'error': 'الطلب غير موجود'}
        
        # إنشاء الفاتورة
        receipt_html = receipt_printer.generate_receipt_html(order)
        
        # تسجيل الطباعة
        order.receipt_printed_at = datetime.now()
        order.receipt_printed = True
        db.session.commit()
        
        logger.info(f"✓ تم طباعة فاتورة للطلب {order.order_number}")
        
        return {
            'success': True,
            'message': 'تم طباعة الفاتورة بنجاح',
            'receipt_html': receipt_html,
            'order_number': order.order_number
        }
    
    except Exception as e:
        logger.error(f"❌ خطأ في طباعة الفاتورة: {e}")
        return {
            'success': False,
            'error': str(e)
        }

# ===== دالة الطباعة التلقائية عند الحالة قيد الانتظار =====
def auto_print_on_pending(order_id):
    """طباعة تلقائية عندما تكون الحالة قيد الانتظار"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return {'success': False, 'error': 'الطلب غير موجود'}
        
        # التحقق من أن الحالة قيد الانتظار
        if order.status != 'pending':
            return {
                'success': False,
                'error': f'الطلب في حالة {order.status}، لا يمكن الطباعة'
            }
        
        # التحقق من عدم طباعة الفاتورة مسبقاً
        if order.receipt_printed:
            return {
                'success': False,
                'error': 'تم طباعة الفاتورة بالفعل لهذا الطلب'
            }
        
        # طباعة الفاتورة
        return print_receipt_for_order(order_id)
    
    except Exception as e:
        logger.error(f"❌ خطأ في الطباعة التلقائية: {e}")
        return {
            'success': False,
            'error': str(e)
        }
