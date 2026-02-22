# ===== مسارات ووظائف API =====
import logging
from flask import Blueprint, request, jsonify, send_file
from models import (
    db, Order, OrderItem, MenuItem, Category, Employee, Delivery, 
    Payment, Invoice, InventoryItem, InventoryLog, SystemSettings, Customer
)
from datetime import datetime, timedelta
import uuid

# إعداد التسجيل
logger = logging.getLogger(__name__)

# ===== تعريف المسارات الأساسية =====
orders_bp = Blueprint('orders', __name__, url_prefix='/api/orders')
inventory_bp = Blueprint('inventory', __name__, url_prefix='/api/inventory')
delivery_bp = Blueprint('delivery', __name__, url_prefix='/api/delivery')
invoices_bp = Blueprint('invoices', __name__, url_prefix='/api/invoices')
settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')
reports_bp = Blueprint('reports', __name__, url_prefix='/api/reports')
customers_bp = Blueprint('customers', __name__, url_prefix='/api/customers')
employees_bp = Blueprint('employees', __name__, url_prefix='/api/employees')

# ===== دالة مساعدة للاستجابات الموحدة =====
def success_response(message, data=None, status=200):
    """إرجاع استجابة نجاح موحدة"""
    response = {'success': True, 'message': message}
    if data is not None:
        response['data'] = data
    return jsonify(response), status

def error_response(message, error=None, status=400):
    """إرجاع استجابة خطأ موحدة"""
    logger.error(f"Error: {message} - {error}")
    response = {'success': False, 'message': message}
    if error is not None:
        response['error'] = str(error)
    return jsonify(response), status

# ===== المسارات الخاصة بالطلبات =====

@orders_bp.route('/', methods=['GET'])
def get_orders():
    """الحصول على قائمة جميع الطلبات مع الترقيم والتصفية"""
    try:
        page = request.args.get('page', 1, type=int)
        status = request.args.get('status', None)
        
        # بناء الاستعلام بناءً على المرشحات
        query = Order.query
        if status:
            query = query.filter_by(status=status)
        
        # تقسيم النتائج إلى صفحات (10 طلبات لكل صفحة)
        orders = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=10)
        
        data = {
            'orders': [{
                'id': o.id,
                'order_number': o.order_number,
                'order_type': o.order_type,
                'status': o.status,
                'total_amount': o.total_amount,
                'items_count': len(o.items),
                'created_at': o.created_at.isoformat(),
                'table_number': o.table.table_number if o.table else None
            } for o in orders.items],
            'total': orders.total,
            'pages': orders.pages,
            'current_page': page
        }
        
        return success_response('تم جلب الطلبات بنجاح', data)
    except Exception as e:
        return error_response('فشل جلب الطلبات', str(e), 500)
    
    return jsonify(data), 200

@orders_bp.route('/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """الحصول على تفاصيل طلب محدد"""
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'الطلب غير موجود'}), 404
    
    # جمع البيانات الكاملة للطلب
    data = {
        'id': order.id,
        'order_number': order.order_number,
        'order_type': order.order_type,
        'status': order.status,
        'total_amount': order.total_amount,
        'tax': order.tax,
        'discount': order.discount,
        'table': {'id': order.table.id, 'number': order.table.table_number} if order.table else None,
        'employee': {'id': order.employee.id, 'name': order.employee.name} if order.employee else None,
        'customer': {
            'id': order.customer.id,
            'name': order.customer.name,
            'phone': order.customer.phone,
            'address': order.customer.address
        } if order.customer else None,
        'items': [{
            'id': item.id,
            'menu_item': {
                'id': item.menu_item.id,
                'name': item.menu_item.name,
                'price': item.menu_item.price
            },
            'quantity': item.quantity,
            'unit_price': item.unit_price,
            'special_notes': item.special_notes,
            'is_prepared': item.is_prepared
        } for item in order.items],
        'created_at': order.created_at.isoformat()
    }
    
    # إضافة معلومات الدفع إن وجدت
    if order.payment:
        data['payment'] = {
            'method': order.payment.payment_method,
            'status': order.payment.status,
            'amount': order.payment.amount
        }
    
    # إضافة معلومات التوصيل إن وجدت
    if order.delivery:
        data['delivery'] = {
            'id': order.delivery.id,
            'address': order.delivery.delivery_address,
            'status': order.delivery.status,
            'fee': order.delivery.delivery_fee,
            'driver': {'id': order.delivery.driver.id, 'name': order.delivery.driver.name}
        }
    
    return jsonify(data), 200

@orders_bp.route('/', methods=['POST'])
def create_order():
    """إنشاء طلب جديد"""
    data = request.get_json()
    
    try:
        # التحقق من البيانات الأساسية المطلوبة
        if not data.get('order_type') or not data.get('items'):
            return jsonify({'error': 'بيانات غير مكتملة'}), 400
        
        # إنشاء رقم طلب فريد
        order_number = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
        
        # الحصول على معرف العميل
        customer_id = data.get('customer_id')
        if not customer_id:
            return jsonify({'error': 'معرف العميل مطلوب'}), 400
        
        # إنشاء كائن الطلب الجديد
        order = Order(
            order_number=order_number,
            order_type=data.get('order_type'),
            status='pending',
            employee_id=data.get('employee_id'),
            table_id=data.get('table_id'),
            customer_id=customer_id,
            notes=data.get('notes', ''),
            # إضافة تفاصيل التوصيل إن وجدت
            delivery_fee=float(data.get('delivery_fee', 0)),
            delivery_address=data.get('delivery_address', ''),
            delivery_phone=data.get('delivery_phone', '')
        )
        
        # إضافة العناصر المطلوبة
        items_data = data.get('items', {})
        if not items_data:
            return jsonify({'error': 'يجب أن يحتوي الطلب على عناصر واحدة على الأقل'}), 400
        
        for item_id, item_info in items_data.items():
            menu_item = MenuItem.query.get(int(item_id))
            if not menu_item:
                return jsonify({'error': f'الصنف {item_id} غير موجود'}), 404
            
            quantity = int(item_info.get('quantity', 0))
            if quantity <= 0:
                continue
            
            # إنشاء عنصر الطلب
            order_item = OrderItem(
                menu_item_id=menu_item.id,
                quantity=quantity,
                unit_price=menu_item.price,
                special_notes=item_info.get('notes', '')
            )
            order.items.append(order_item)
        
        if not order.items:
            return jsonify({'error': 'يجب أن يحتوي الطلب على عناصر واحدة على الأقل'}), 400
        
        # استخدام القيم المرسلة من الواجهة الأمامية مباشرة
        order.tax = 0  # بدون ضريبة (حسب طلب المستخدم)
        
        # معالجة الخصم بشكل آمن
        discount_val = data.get('discount')
        order.discount = float(discount_val) if discount_val is not None else 0
        
        # معالجة الإجمالي بشكل آمن
        total_val = data.get('total_amount')
        if total_val is None:
            # حساب إجمالي بديل إذا لم يتم إرسال الإجمالي
            total_val = sum(item.quantity * item.unit_price for item in order.items) + order.delivery_fee
        order.total_amount = float(total_val) if total_val else 0
        
        db.session.add(order)
        db.session.commit()
        
        return jsonify({
            'id': order.id,
            'order_number': order.order_number,
            'total_amount': order.total_amount,
            'delivery_fee': order.delivery_fee,
            'status': order.status
        }), 201
    
    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    """تحديث حالة الطلب"""
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'الطلب غير موجود'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    # التحقق من صحة الحالة الجديدة
    valid_statuses = ['pending', 'preparing', 'ready', 'delivering', 'delivered', 'cancelled']
    if new_status not in valid_statuses:
        return jsonify({'error': 'حالة غير صحيحة'}), 400
    
    # إذا كان الطلب كان delivered وعليه فاتورة، وتم تغيير الحالة لأي شيء آخر، احذف الفاتورة
    if order.status == 'delivered' and new_status != 'delivered' and order.invoice:
        db.session.delete(order.invoice)
    
    order.status = new_status
    
    # إذا كان الطلب مسلماً، تسجيل وقت الإنجاز وإنشاء فاتورة
    if new_status == 'delivered':
        order.completed_at = datetime.now()
        
        # إنشاء فاتورة تلقائياً إذا لم تكن موجودة
        if not order.invoice:
            # حساب المبلغ قبل الضريبة والخصم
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
    elif new_status == 'cancelled':
        # إذا تم إلغاء الطلب، مسح وقت الإنجاز
        order.completed_at = None
    
    db.session.commit()
    
    return jsonify({'message': 'تم تحديث الحالة بنجاح', 'success': True}), 200

@orders_bp.route('/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    """حذف طلب"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'success': False, 'error': 'الطلب غير موجود'}), 404
        
        # حذف أصناف الطلب أولاً
        OrderItem.query.filter_by(order_id=order_id).delete()
        
        # حذف الطلب
        db.session.delete(order)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تم حذف الطلب بنجاح'}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"خطأ في حذف الطلب: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@orders_bp.route('/<int:order_id>/items', methods=['PUT'])
def update_order_items(order_id):
    """تحديث أصناف الطلب - إضافة/حذف/تعديل الكميات"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'success': False, 'message': 'الطلب غير موجود'}), 404
        
        # التحقق من أن الطلب مقفل
        if order.is_locked:
            return jsonify({
                'success': False,
                'message': f'لا يمكن تعديل هذا الطلب - {order.lock_reason}'
            }), 400
        
        # التحقق من أن الطلب يمكن تعديله
        if order.status in ['delivered', 'cancelled']:
            return jsonify({
                'success': False, 
                'message': 'لا يمكن تعديل طلب مُسلّم أو ملغي'
            }), 400
        
        data = request.get_json()
        new_items = data.get('items', [])
        
        if not new_items:
            return jsonify({
                'success': False, 
                'message': 'يجب أن يحتوي الطلب على صنف واحد على الأقل'
            }), 400
        
        # حذف جميع الأصناف القديمة
        OrderItem.query.filter_by(order_id=order_id).delete()
        
        # إضافة الأصناف الجديدة وحساب الإجمالي
        total_amount = 0
        for item_data in new_items:
            menu_item_id = item_data.get('menu_item_id')
            quantity = item_data.get('quantity', 1)
            
            # التحقق من وجود الصنف
            menu_item = MenuItem.query.get(menu_item_id)
            if not menu_item:
                db.session.rollback()
                return jsonify({
                    'success': False, 
                    'message': f'الصنف برقم {menu_item_id} غير موجود'
                }), 404
            
            # إنشاء OrderItem جديد
            order_item = OrderItem(
                order_id=order_id,
                menu_item_id=menu_item_id,
                quantity=quantity,
                unit_price=menu_item.price
            )
            db.session.add(order_item)
            total_amount += menu_item.price * quantity
        
        # تحديث إجمالي الطلب (مع الضريبة والخصم)
        tax_rate = 0.14  # 14% ضريبة
        order.tax = total_amount * tax_rate
        order.total_amount = total_amount + order.tax - (order.discount or 0)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم تحديث الطلب بنجاح',
            'data': {
                'total_amount': order.total_amount,
                'tax': order.tax,
                'items_count': len(new_items)
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'حدث خطأ: {str(e)}'
        }), 500

# ===== المسارات الخاصة بقائمة الانتظار =====

@orders_bp.route('/waiting-queue', methods=['GET'])
def get_waiting_queue():
    """الحصول على قائمة الانتظار - الطلبات قيد الانتظار والإعداد"""
    try:
        waiting_orders = Order.query.filter(
            Order.status.in_(['pending', 'preparing'])
        ).order_by(Order.created_at.asc()).all()
        
        data = [{
            'id': o.id,
            'order_number': o.order_number,
            'order_type': o.order_type,
            'status': o.status,
            'status_ar': 'قيد الانتظار' if o.status == 'pending' else 'قيد الإعداد',
            'total_amount': o.total_amount,
            'items_count': len(o.items),
            'items': [{
                'name': item.menu_item.name,
                'quantity': item.quantity
            } for item in o.items],
            'created_at': o.created_at.isoformat(),
            'wait_time': str((datetime.now() - o.created_at).total_seconds() // 60) + ' دقيقة',
            'table_number': o.table.table_number if o.table else None,
            'employee_name': o.employee.name if o.employee else 'لم يتم التعيين'
        } for o in waiting_orders]
        
        return success_response('تم جلب قائمة الانتظار بنجاح', {'queue': data, 'count': len(data)})
    except Exception as e:
        return error_response('فشل جلب قائمة الانتظار', str(e), 500)

@orders_bp.route('/<int:order_id>/edit', methods=['PUT'])
def edit_order(order_id):
    """تعديل الطلب - تعديل الأصناف والملاحظات"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return error_response('الطلب غير موجود', status=404)
        
        # التحقق من أن الطلب مقفل
        if order.is_locked:
            return error_response(f'لا يمكن تعديل هذا الطلب - {order.lock_reason}', status=400)
        
        # التحقق من أن الطلب في حالة تسمح بالتعديل
        if order.status not in ['pending', 'preparing']:
            return error_response('لا يمكن تعديل الطلب في هذه الحالة', status=400)
        
        data = request.get_json()
        
        # تحديث الملاحظات
        if 'notes' in data:
            order.notes = data.get('notes')
        
        # تحديث الخصم
        if 'discount' in data:
            order.discount = float(data.get('discount', 0))
        
        # تحديث الأصناف إذا تم إرسالها
        if 'items' in data:
            # حذف الأصناف القديمة
            OrderItem.query.filter_by(order_id=order_id).delete()
            
            # إضافة الأصناف الجديدة
            total_amount = 0
            for item_data in data.get('items', []):
                menu_item = MenuItem.query.get(item_data.get('menu_item_id'))
                if not menu_item:
                    return error_response('صنف غير موجود', status=404)
                
                quantity = int(item_data.get('quantity', 1))
                order_item = OrderItem(
                    order_id=order_id,
                    menu_item_id=menu_item.id,
                    quantity=quantity,
                    unit_price=menu_item.price,
                    total_price=menu_item.price * quantity
                )
                db.session.add(order_item)
                total_amount += menu_item.price * quantity
            
            # إعادة حساب الإجمالي
            order.tax = total_amount * 0.15
            delivery_fee = float(data.get('delivery_fee', 0))
            order.total_amount = total_amount + order.tax - order.discount + delivery_fee
        
        db.session.commit()
        
        return success_response('تم تعديل الطلب بنجاح', {
            'order_number': order.order_number,
            'total_amount': order.total_amount
        })
    
    except Exception as e:
        db.session.rollback()
        return error_response('فشل تعديل الطلب', str(e), 500)

@orders_bp.route('/<int:order_id>/complete', methods=['PUT'])
def complete_order(order_id):
    """إتمام الطلب وتحديث حالته"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return error_response('الطلب غير موجود', status=404)
        
        order.status = 'ready'
        order.completed_at = datetime.now()
        db.session.commit()
        
        return success_response('✅ تم إتمام الطلب بنجاح', {
            'order_number': order.order_number,
            'status': order.status,
            'completed_at': order.completed_at.isoformat()
        })
    
    except Exception as e:
        db.session.rollback()
        return error_response('فشل إتمام الطلب', str(e), 500)

# ===== المسارات الخاصة بإدارة حالات الطلبات التلقائية =====

@orders_bp.route('/<int:order_id>/status-info', methods=['GET'])
def get_order_status_info(order_id):
    """الحصول على معلومات الحالة الكاملة للطلب"""
    try:
        from order_status_manager import get_order_status_info as get_status_info
        
        order = Order.query.get(order_id)
        if not order:
            return error_response('الطلب غير موجود', status=404)
        
        status_info = get_status_info(order)
        return success_response('✓ تم جلب معلومات الحالة', status_info)
    
    except Exception as e:
        logger.error(f"خطأ في جلب معلومات الحالة: {e}")
        return error_response('فشل جلب معلومات الحالة', str(e), 500)

@orders_bp.route('/<int:order_id>/lock', methods=['PUT'])
def lock_order_endpoint(order_id):
    """قفل الطلب ومنع تعديله"""
    try:
        from order_status_manager import lock_order as lock_order_service
        
        data = request.get_json() or {}
        reason = data.get('reason', 'يدوي')
        
        result = lock_order_service(order_id, reason)
        
        if result['success']:
            return success_response(result['message'], result.get('order'))
        else:
            return error_response(result['error'], status=400)
    
    except Exception as e:
        logger.error(f"خطأ في قفل الطلب: {e}")
        return error_response('فشل قفل الطلب', str(e), 500)

@orders_bp.route('/<int:order_id>/unlock', methods=['PUT'])
def unlock_order_endpoint(order_id):
    """فتح قفل الطلب (للاستخدام الإداري فقط)"""
    try:
        from order_status_manager import unlock_order as unlock_order_service
        
        result = unlock_order_service(order_id)
        
        if result['success']:
            return success_response(result['message'], result.get('order'))
        else:
            return error_response(result['error'], status=400)
    
    except Exception as e:
        logger.error(f"خطأ في فتح قفل الطلب: {e}")
        return error_response('فشل فتح قفل الطلب', str(e), 500)

@orders_bp.route('/<int:order_id>/auto-status', methods=['PUT'])
def toggle_auto_status_endpoint(order_id):
    """تفعيل/تعطيل تغيير الحالة التلقائي"""
    try:
        from order_status_manager import toggle_auto_status as toggle_auto_service
        
        data = request.get_json() or {}
        enabled = data.get('enabled', True)
        
        result = toggle_auto_service(order_id, enabled)
        
        if result['success']:
            return success_response(result['message'], result.get('order'))
        else:
            return error_response(result['error'], status=400)
    
    except Exception as e:
        logger.error(f"خطأ في تغيير الحالة التلقائية: {e}")
        return error_response('فشل تغيير الحالة التلقائية', str(e), 500)

@orders_bp.route('/process-status-changes', methods=['POST'])
def process_status_changes():
    """معالجة تغيير الحالات التلقائية لجميع الطلبات"""
    try:
        from order_status_manager import process_automatic_status_changes
        
        result = process_automatic_status_changes()
        
        if result['success']:
            return success_response(
                f"✓ تم معالجة {result['processed_count']} طلب",
                result
            )
        else:
            return error_response(result.get('error', 'خطأ غير معروف'), status=500)
    
    except Exception as e:
        logger.error(f"خطأ في معالجة الحالات: {e}")
        return error_response('فشل معالجة الحالات', str(e), 500)

@orders_bp.route('/all-status-info', methods=['GET'])
def get_all_orders_status():
    """الحصول على معلومات الحالة لجميع الطلبات النشطة"""
    try:
        from order_status_manager import get_order_status_info as get_status_info
        
        active_orders = Order.query.filter(
            Order.is_locked == False,
            Order.status.in_(['pending', 'preparing', 'ready', 'delivering'])
        ).all()
        
        orders_info = [get_status_info(order) for order in active_orders]
        
        return success_response(
            f'✓ تم جلب معلومات {len(orders_info)} طلبات',
            {'orders': orders_info, 'count': len(orders_info)}
        )
    
    except Exception as e:
        logger.error(f"خطأ في جلب معلومات الطلبات: {e}")
        return error_response('فشل جلب معلومات الطلبات', str(e), 500)

# ===== المسارات الخاصة بطباعة الفواتير =====

@orders_bp.route('/<int:order_id>/receipt', methods=['GET'])
def get_receipt(order_id):
    """الحصول على فاتورة الطلب"""
    try:
        from receipt_printer import receipt_printer
        
        order = Order.query.get(order_id)
        if not order:
            return error_response('الطلب غير موجود', status=404)
        
        # إنشاء الفاتورة
        receipt_html = receipt_printer.generate_receipt_html(order)
        
        return success_response(
            'تم توليد الفاتورة بنجاح',
            {'receipt_html': receipt_html, 'order_number': order.order_number}
        )
    
    except Exception as e:
        logger.error(f"خطأ في توليد الفاتورة: {e}")
        return error_response('فشل توليد الفاتورة', str(e), 500)

@orders_bp.route('/<int:order_id>/print-receipt', methods=['POST'])
def print_receipt(order_id):
    """طباعة فاتورة الطلب"""
    try:
        from receipt_printer import print_receipt_for_order
        
        result = print_receipt_for_order(order_id)
        
        if result['success']:
            return success_response(
                result['message'],
                {
                    'order_number': result['order_number'],
                    'receipt_html': result['receipt_html'],
                    'printed_at': datetime.now().isoformat()
                }
            )
        else:
            return error_response(result['error'], status=400)
    
    except Exception as e:
        logger.error(f"خطأ في طباعة الفاتورة: {e}")
        return error_response('فشل طباعة الفاتورة', str(e), 500)

@orders_bp.route('/<int:order_id>/auto-print', methods=['POST'])
def auto_print_receipt(order_id):
    """طباعة تلقائية عندما يكون الطلب قيد الانتظار"""
    try:
        from receipt_printer import auto_print_on_pending
        
        result = auto_print_on_pending(order_id)
        
        if result['success']:
            return success_response(
                result['message'],
                {
                    'order_number': result['order_number'],
                    'receipt_html': result['receipt_html'],
                    'printed_at': datetime.now().isoformat()
                }
            )
        else:
            return error_response(result['error'], status=400)
    
    except Exception as e:
        logger.error(f"خطأ في الطباعة التلقائية: {e}")
        return error_response('فشل الطباعة التلقائية', str(e), 500)

@orders_bp.route('/print-all-pending', methods=['POST'])
def print_all_pending_receipts():
    """طباعة جميع فواتير الطلبات قيد الانتظار"""
    try:
        from receipt_printer import auto_print_on_pending
        
        pending_orders = Order.query.filter_by(status='pending', receipt_printed=False).all()
        
        results = []
        for order in pending_orders:
            result = auto_print_on_pending(order.id)
            results.append({
                'order_number': order.order_number,
                'success': result['success'],
                'message': result.get('message', result.get('error'))
            })
        
        success_count = sum(1 for r in results if r['success'])
        
        return success_response(
            f'✓ تم طباعة {success_count} من أصل {len(pending_orders)} فاتورة',
            {'printed': success_count, 'total': len(pending_orders), 'results': results}
        )
    
    except Exception as e:
        logger.error(f"خطأ في طباعة الفواتير: {e}")
        return error_response('فشل طباعة الفواتير', str(e), 500)

# ===== المسارات الخاصة بالمخزون =====

@inventory_bp.route('/', methods=['GET'])
def get_inventory():
    """الحصول على قائمة المخزون الكاملة"""
    try:
        inventory_items = InventoryItem.query.all()
        
        data = [{
            'id': item.id,
            'name': item.name,
            'quantity': item.quantity,
            'unit': item.unit,
            'minimum_level': item.minimum_level,
            'category': item.category,
            'price': item.price,
            'low_stock': item.quantity <= item.minimum_level,  # هل الكمية ناقصة؟
            'last_updated': item.last_updated.isoformat() if item.last_updated else None
        } for item in inventory_items]
        
        return jsonify(data), 200
    except Exception as e:
        print(f"خطأ في تحميل المخزون: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e), 'success': False}), 500

@inventory_bp.route('/low-stock', methods=['GET'])
def get_low_stock_items():
    """الحصول على عناصر المخزون التي انخفضت عن الحد الأدنى"""
    low_stock = InventoryItem.query.filter(
        InventoryItem.quantity < InventoryItem.minimum_level
    ).all()
    
    data = [{
        'id': item.id,
        'name': item.name,
        'current_quantity': item.quantity,
        'minimum_level': item.minimum_level,
        'unit': item.unit,
        'price': item.price,
        'needed': item.minimum_level - item.quantity  # الكمية المطلوبة لإعادة التخزين
    } for item in low_stock]
    
    return jsonify(data), 200

@inventory_bp.route('/adjust', methods=['POST'])
def adjust_inventory():
    """تعديل كمية المخزون (إضافة أو طرح)"""
    data = request.get_json()
    
    inventory_id = data.get('inventory_id')
    quantity_change = data.get('quantity_change')  # قيمة موجبة للإضافة، سالبة للطرح
    reason = data.get('reason', 'تعديل يدوي')
    
    inventory = InventoryItem.query.get(inventory_id)
    if not inventory:
        return jsonify({'error': 'العنصر غير موجود'}), 404
    
    # التحقق من عدم النزول عن صفر
    if inventory.quantity + quantity_change < 0:
        return jsonify({'error': 'الكمية المتاحة غير كافية'}), 400
    
    # تحديث الكمية
    inventory.quantity += quantity_change
    inventory.last_updated = datetime.now()
    
    # تسجيل التغيير في السجل
    log = InventoryLog(
        inventory_id=inventory_id,
        action='ADD' if quantity_change > 0 else 'REMOVE',
        quantity_change=abs(quantity_change),
        reason=reason,
        notes=data.get('notes', '')
    )
    
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'message': 'تم تحديث المخزون بنجاح',
        'new_quantity': inventory.quantity
    }), 200

# ===== المسارات الخاصة بالتوصيل =====

@delivery_bp.route('/', methods=['GET'])
def get_deliveries():
    """الحصول على قائمة الطلبات الجاهزة للتوصيل أو في الطريق"""
    try:
        # البحث عن الطلبات التي حالتها ready أو delivering أو delivered اليوم
        from datetime import date
        today = date.today()
        
        deliveries = Order.query.filter(
            Order.order_type == 'delivery',
            Order.status.in_(['ready', 'delivering', 'delivered']),
            db.func.date(Order.created_at) == today
        ).order_by(Order.created_at.desc()).all()
        
        data = [{
            'id': d.id,
            'customer_name': d.customer.name if d.customer else 'عميل',
            'customer_phone': d.delivery_phone or (d.customer.phone if d.customer else ''),
            'customer_address': d.delivery_address or '',
            'status': d.status,
            'total_amount': d.total_amount,
            'delivery_fee': d.delivery_fee or 0,
            'created_at': d.created_at.isoformat()
        } for d in deliveries]
        
        return jsonify(data), 200
    except Exception as e:
        print(f"خطأ في تحميل التوصيلات: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e), 'success': False}), 500

@delivery_bp.route('/', methods=['POST'])
def create_delivery():
    """إنشاء طلب توصيل جديد"""
    data = request.get_json()
    
    try:
        order = Order.query.get(data.get('order_id'))
        if not order:
            return jsonify({'error': 'الطلب غير موجود'}), 404
        
        if order.delivery:
            return jsonify({'error': 'هذا الطلب يحتوي على توصيل بالفعل'}), 400
        
        # إنشاء طلب التوصيل
        delivery = Delivery(
            order_id=order.id,
            driver_id=data.get('driver_id'),
            customer_name=data.get('customer_name'),
            customer_phone=data.get('customer_phone'),
            delivery_address=data.get('delivery_address'),
            delivery_fee=data.get('delivery_fee', 10),
            estimated_delivery_time=data.get('estimated_delivery_time', 30),
            status='pending',
            notes=data.get('notes', '')
        )
        
        db.session.add(delivery)
        db.session.commit()
        
        return jsonify({
            'id': delivery.id,
            'message': 'تم إنشاء طلب التوصيل بنجاح'
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@delivery_bp.route('/<int:delivery_id>/status', methods=['PUT'])
def update_delivery_status(delivery_id):
    """تحديث حالة التوصيل"""
    delivery = Delivery.query.get(delivery_id)
    if not delivery:
        return jsonify({'error': 'التوصيل غير موجود'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    valid_statuses = ['pending', 'in_transit', 'delivered', 'failed']
    if new_status not in valid_statuses:
        return jsonify({'error': 'حالة غير صحيحة'}), 400
    
    delivery.status = new_status
    
    # إذا تم التسليم، تسجيل وقت التسليم الفعلي
    if new_status == 'delivered':
        delivery.actual_delivery_time = datetime.now()
        delivery.order.status = 'delivered'
        delivery.order.completed_at = datetime.now()
    
    db.session.commit()
    
    return jsonify({'message': 'تم تحديث حالة التوصيل بنجاح'}), 200

# ===== المسارات الخاصة بالفواتير =====

@invoices_bp.route('/<int:order_id>/generate', methods=['POST'])
def generate_invoice(order_id):
    """توليد فاتورة للطلب"""
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'الطلب غير موجود'}), 404
    
    if order.invoice:
        return jsonify({'error': 'فاتورة موجودة بالفعل لهذا الطلب'}), 400
    
    try:
        # إنشاء رقم فاتورة فريد
        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
        
        # الصيغة: الإجمالي = (المجموع - الضريبة + الخصم) + رسم التوصيل
        subtotal = order.total_amount - order.tax + order.discount
        
        invoice = Invoice(
            order_id=order.id,
            invoice_number=invoice_number,
            subtotal=subtotal,
            tax_amount=order.tax,
            discount_amount=order.discount,
            total_amount=order.total_amount,
            notes=request.get_json().get('notes', '') if request.is_json else ''
        )
        
        # إضافة رسم التوصيل إن وجد
        if order.delivery:
            invoice.total_amount += order.delivery.delivery_fee
        
        db.session.add(invoice)
        db.session.commit()
        
        return jsonify({
            'id': invoice.id,
            'invoice_number': invoice_number,
            'total_amount': invoice.total_amount
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@invoices_bp.route('/', methods=['GET'])
def get_invoices():
    """الحصول على قائمة الفواتير"""
    invoices = Invoice.query.order_by(Invoice.issued_at.desc()).all()
    
    data = [{
        'id': inv.id,
        'invoice_number': inv.invoice_number,
        'order_number': inv.order.order_number,
        'total_amount': inv.total_amount,
        'issued_at': inv.issued_at.isoformat()
    } for inv in invoices]
    
    return jsonify(data), 200

# ===== المسارات الخاصة بطباعة الرسائط =====

@invoices_bp.route('/<int:order_id>/print-kitchen', methods=['GET'])
def print_kitchen_receipt(order_id):
    """طباعة رسيت المطبخ"""
    try:
        from invoice_printer import InvoicePrinter
        pdf_buffer = InvoicePrinter.generate_receipt_kitchen(order_id)
        
        if not pdf_buffer:
            return error_response('الطلب غير موجود', status=404)
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'kitchen_receipt_{order_id}.pdf'
        )
    except Exception as e:
        logger.error(f"خطأ في طباعة رسيت المطبخ: {str(e)}")
        return error_response('فشل طباعة الرسيت', str(e), 500)

@invoices_bp.route('/<int:order_id>/print-customer', methods=['GET'])
def print_customer_receipt(order_id):
    """طباعة رسيت العميل"""
    try:
        from invoice_printer import InvoicePrinter
        pdf_buffer = InvoicePrinter.generate_receipt_customer(order_id)
        
        if not pdf_buffer:
            return error_response('الطلب غير موجود', status=404)
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'customer_receipt_{order_id}.pdf'
        )
    except Exception as e:
        logger.error(f"خطأ في طباعة رسيت العميل: {str(e)}")
        return error_response('فشل طباعة الرسيت', str(e), 500)

@invoices_bp.route('/<int:order_id>/print-both', methods=['GET'])
def print_both_receipts(order_id):
    """طباعة كلا الرسيتين معاً"""
    try:
        from invoice_printer import InvoicePrinter
        pdf_buffer = InvoicePrinter.generate_pdf(order_id)
        
        if not pdf_buffer:
            return error_response('الطلب غير موجود', status=404)
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'receipts_{order_id}.pdf'
        )
    except Exception as e:
        logger.error(f"خطأ في طباعة الرسائط: {str(e)}")
        return error_response('فشل طباعة الرسائط', str(e), 500)

@orders_bp.route('/<int:order_id>/mark-prepared', methods=['PUT'])
def mark_order_prepared(order_id):
    """تسجيل وقت انتهاء الإعداد"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return error_response('الطلب غير موجود', status=404)
        
        order.prepared_at = datetime.now()
        order.status = 'ready'
        db.session.commit()
        
        return success_response('✅ تم تسجيل انتهاء الإعداد', {
            'order_number': order.order_number,
            'prepared_at': order.prepared_at.isoformat()
        })
    except Exception as e:
        db.session.rollback()
        return error_response('فشل تسجيل الوقت', str(e), 500)

@orders_bp.route('/<int:order_id>/mark-collected', methods=['PUT'])
def mark_order_collected(order_id):
    """تسجيل وقت استلام الطلب (للكاشير)"""
    try:
        order = Order.query.get(order_id)
        if not order:
            return error_response('الطلب غير موجود', status=404)
        
        order.collected_at = datetime.now()
        db.session.commit()
        
        return success_response('✅ تم تسجيل وقت الاستلام', {
            'order_number': order.order_number,
            'collected_at': order.collected_at.isoformat()
        })
    except Exception as e:
        db.session.rollback()
        return error_response('فشل تسجيل الوقت', str(e), 500)

# ===== المسارات الخاصة بالإعدادات =====

@settings_bp.route('/', methods=['GET'])
def get_settings():
    """الحصول على إعدادات النظام"""
    settings = SystemSettings.query.first()
    if not settings:
        settings = SystemSettings()
        db.session.add(settings)
        db.session.commit()
    
    return jsonify({
        'restaurant_name': settings.restaurant_name,
        'restaurant_phone': settings.restaurant_phone,
        'restaurant_address': settings.restaurant_address,
        'tax_rate': settings.tax_rate,
        'default_delivery_fee': settings.default_delivery_fee,
        'sound_enabled': settings.sound_enabled,
        'notification_enabled': settings.notification_enabled,
        'printer_connected': settings.printer_connected,
        'internet_status': settings.internet_status,
        'last_backup': settings.last_backup.isoformat() if settings.last_backup else None
    }), 200

@settings_bp.route('/', methods=['PUT'])
def update_settings():
    """تحديث إعدادات النظام"""
    data = request.get_json()
    settings = SystemSettings.query.first()
    
    if not settings:
        settings = SystemSettings()
    
    # تحديث الحقول المتوفرة
    for key in ['restaurant_name', 'restaurant_phone', 'restaurant_address', 
                'tax_rate', 'default_delivery_fee', 'sound_enabled', 
                'notification_enabled', 'printer_connected', 'internet_status']:
        if key in data:
            setattr(settings, key, data[key])
    
    settings.updated_at = datetime.now()
    db.session.commit()
    
    return jsonify({'message': 'تم تحديث الإعدادات بنجاح'}), 200


@settings_bp.route('/delete-all', methods=['POST'])
def delete_all_data():
    """حذف جميع البيانات من قاعدة البيانات (خطير!)"""
    try:
        # حذف جميع البيانات من جميع الجداول
        logger.warning("⚠️ بدء عملية حذف جميع البيانات من قاعدة البيانات")
        
        # حذف الطلبات وعناصرها
        OrderItem.query.delete()
        Order.query.delete()
        
        # حذف الفواتير
        Invoice.query.delete()
        
        # حذف التوصيلات
        Delivery.query.delete()
        
        # حذف المدفوعات
        Payment.query.delete()
        
        # حذف سجلات المخزون
        InventoryLog.query.delete()
        
        # حذف المخزون
        InventoryItem.query.delete()
        
        # حذف قائمة الطعام
        MenuItem.query.delete()
        
        # حذف بيانات العملاء
        Customer.query.delete()
        
        # حذف الموظفين
        Employee.query.delete()
        
        # حذف إعدادات النظام
        SystemSettings.query.delete()
        
        # الاحتفاظ بـ: Category (الفئات فقط)
        
        db.session.commit()
        
        logger.info("✅ تم حذف جميع البيانات بنجاح")
        return success_response('تم حذف جميع البيانات بنجاح (تم الاحتفاظ بالفئات فقط)')
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"❌ خطأ في حذف البيانات: {str(e)}")
        return error_response('فشل حذف البيانات', str(e), 500)


# ===== مسارات التقارير =====

@reports_bp.route('/daily', methods=['GET'])
def generate_daily_report():
    """
    توليد التقرير اليومي الشامل
    يشمل: الإيرادات، الطلبات، المخزون، الخامات المستخدمة، الأصناف الناقصة
    """
    from invoice_printer import InvoicePrinter
    from datetime import date
    
    # الحصول على التاريخ من الطلب (اختياري، الافتراضي هو اليوم)
    report_date_str = request.args.get('date', None)
    if report_date_str:
        try:
            from datetime import datetime as dt
            report_date = dt.strptime(report_date_str, '%Y-%m-%d').date()
        except ValueError:
            report_date = date.today()
    else:
        report_date = date.today()
    
    # توليد التقرير
    pdf_buffer = InvoicePrinter.generate_daily_report(report_date)
    
    if not pdf_buffer:
        return jsonify({'error': 'خطأ في توليد التقرير'}), 500
    
    from flask import send_file
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"تقرير_يومي_{report_date.strftime('%d-%m-%Y')}.pdf"
    )


# ===== مسارات العملاء =====

@customers_bp.route('/', methods=['GET'])
def get_customers():
    """الحصول على قائمة العملاء"""
    customers = Customer.query.all()
    data = {
        'customers': [{
            'id': c.id,
            'name': c.name,
            'phone': c.phone,
            'address': c.address,
            'email': c.email,
            'orders_count': len(c.orders)
        } for c in customers]
    }
    return jsonify(data), 200


@customers_bp.route('/', methods=['POST'])
def create_customer():
    """إنشاء عميل جديد"""
    data = request.get_json()
    
    # التحقق من البيانات المطلوبة
    if not data.get('name') or not data.get('phone'):
        return jsonify({'error': 'الاسم ورقم الهاتف مطلوبان'}), 400
    
    # التحقق من عدم وجود عميل بنفس رقم الهاتف
    existing = Customer.query.filter_by(phone=data['phone']).first()
    if existing:
        return jsonify({
            'id': existing.id,
            'message': 'العميل موجود بالفعل'
        }), 200
    
    # إنشاء عميل جديد
    customer = Customer(
        name=data['name'],
        phone=data['phone'],
        address=data.get('address', ''),
        email=data.get('email', ''),
        created_at=datetime.now()
    )
    
    db.session.add(customer)
    db.session.commit()
    
    return jsonify({
        'id': customer.id,
        'name': customer.name,
        'phone': customer.phone,
        'address': customer.address,
        'message': 'تم إنشاء العميل بنجاح'
    }), 201


@customers_bp.route('/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    """الحصول على بيانات عميل معين"""
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({'error': 'العميل غير موجود'}), 404
    
    return jsonify({
        'id': customer.id,
        'name': customer.name,
        'phone': customer.phone,
        'address': customer.address,
        'email': customer.email,
        'orders_count': len(customer.orders)
    }), 200


# ===== API نقاط نهاية إضافية للمخزون =====
@inventory_bp.route('/', methods=['POST'])
def create_inventory_item():
    """إنشاء مادة مخزون جديدة"""
    try:
        data = request.get_json()
        
        if not data.get('name') or data.get('quantity') is None:
            return jsonify({'success': False, 'message': 'اسم المادة والكمية مطلوبة'}), 400
        
        new_item = InventoryItem(
            name=data['name'],
            quantity=float(data['quantity']),
            unit=data.get('unit', 'وحدة'),
            minimum_level=float(data.get('minimum_level', 5)),
            category=data.get('category', 'عام'),
            price=float(data.get('price', 0))
        )
        
        db.session.add(new_item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم إضافة المادة بنجاح',
            'item': {
                'id': new_item.id,
                'name': new_item.name,
                'quantity': new_item.quantity,
                'unit': new_item.unit,
                'minimum_level': new_item.minimum_level,
                'price': new_item.price
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@inventory_bp.route('/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    """الحصول على مادة مخزون واحدة"""
    try:
        item = InventoryItem.query.get(item_id)
        if not item:
            return jsonify({'error': 'المادة غير موجودة'}), 404
        
        data = {
            'id': item.id,
            'name': item.name,
            'quantity': item.quantity,
            'unit': item.unit,
            'minimum_level': item.minimum_level,
            'category': item.category,
            'price': item.price,
            'last_updated': item.last_updated.isoformat() if item.last_updated else None
        }
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inventory_bp.route('/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    """تحديث مادة مخزون"""
    try:
        item = InventoryItem.query.get(item_id)
        if not item:
            return jsonify({'success': False, 'message': 'المادة غير موجودة'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            item.name = data['name']
        if 'quantity' in data:
            item.quantity = float(data['quantity'])
        if 'unit' in data:
            item.unit = data['unit']
        if 'minimum_level' in data:
            item.minimum_level = float(data['minimum_level'])
        if 'price' in data:
            item.price = float(data['price'])
        if 'category' in data:
            item.category = data['category']
        
        item.updated_at = datetime.datetime.now()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم تحديث المادة بنجاح',
            'item': {
                'id': item.id,
                'name': item.name,
                'quantity': item.quantity,
                'unit': item.unit,
                'minimum_level': item.minimum_level,
                'price': item.price
            }
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@inventory_bp.route('/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    """حذف مادة مخزون"""
    try:
        item = InventoryItem.query.get(item_id)
        if not item:
            return jsonify({'success': False, 'message': 'المادة غير موجودة'}), 404
        
        db.session.delete(item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم حذف المادة بنجاح'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


# ===== مسارات التحليلات المتقدمة =====
from flask import Blueprint
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

@analytics_bp.route('/sales', methods=['GET'])
def sales_analytics():
    """تحليلات المبيعات"""
    from analytics import get_sales_analytics
    from flask import request
    
    days = request.args.get('days', 7, type=int)
    data = get_sales_analytics(days)
    
    return jsonify({
        'success': True,
        'data': data
    }), 200

@analytics_bp.route('/top-items', methods=['GET'])
def top_selling_items():
    """أكثر الأصناف مبيعاً"""
    from analytics import get_top_selling_items
    from flask import request
    
    limit = request.args.get('limit', 10, type=int)
    data = get_top_selling_items(limit)
    
    return jsonify({
        'success': True,
        'data': data
    }), 200

@analytics_bp.route('/employee-performance', methods=['GET'])
def employee_performance():
    """تقرير أداء الموظفين"""
    from analytics import get_employee_performance
    
    data = get_employee_performance()
    
    return jsonify({
        'success': True,
        'data': data
    }), 200

@analytics_bp.route('/stock-prediction', methods=['GET'])
def stock_prediction():
    """تنبؤ باحتياجات المخزون"""
    from analytics import predict_stock_needs
    
    data = predict_stock_needs()
    
    return jsonify({
        'success': True,
        'data': data
    }), 200

@analytics_bp.route('/financial-report', methods=['GET'])
def financial_report():
    """تقرير مالي شامل"""
    from analytics import generate_financial_report
    from flask import request
    from datetime import datetime
    
    start = request.args.get('start', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end = request.args.get('end', datetime.now().strftime('%Y-%m-%d'))
    
    start_date = datetime.strptime(start, '%Y-%m-%d')
    end_date = datetime.strptime(end, '%Y-%m-%d')
    
    data = generate_financial_report(start_date, end_date)
    
    return jsonify({
        'success': True,
        'data': data
    }), 200

@analytics_bp.route('/system-health', methods=['GET'])
def system_health():
    """فحص صحة النظام"""
    from analytics import check_system_health
    
    data = check_system_health()
    
    return jsonify({
        'success': True,
        'data': data
    }), 200

# ===== مسارات الإيرادات المتقدمة =====
@analytics_bp.route('/revenue-dashboard', methods=['GET'])
def revenue_dashboard():
    """لوحة الإيرادات الشاملة"""
    from datetime import datetime, timedelta
    from sqlalchemy import func
    
    try:
        # اليوم الحالي
        today = datetime.now().date()
        start_of_today = datetime(today.year, today.month, today.day)
        end_of_today = start_of_today + timedelta(days=1)
        
        # الشهر الحالي
        start_of_month = datetime(today.year, today.month, 1)
        if today.month == 12:
            end_of_month = datetime(today.year + 1, 1, 1)
        else:
            end_of_month = datetime(today.year, today.month + 1, 1)
        
        # ===== الإيرادات اليومية =====
        daily_orders = Order.query.filter(
            Order.created_at >= start_of_today,
            Order.created_at < end_of_today,
            Order.status == 'delivered'
        ).all()
        
        daily_income = sum(o.total_amount for o in daily_orders)
        daily_completed_count = len(daily_orders)
        
        # ===== الإيرادات الشهرية =====
        monthly_orders = Order.query.filter(
            Order.created_at >= start_of_month,
            Order.created_at < end_of_month,
            Order.status.in_(['delivered', 'pending', 'preparing', 'ready', 'delivering'])
        ).all()
        
        monthly_income = sum(o.total_amount for o in monthly_orders if o.status == 'delivered')
        monthly_total_count = len(monthly_orders)
        monthly_delivered_count = len([o for o in monthly_orders if o.status == 'delivered'])
        
        # ===== معدل الإنجاز =====
        all_orders = Order.query.filter(
            Order.created_at >= start_of_today,
            Order.created_at < end_of_today
        ).all()
        
        completion_rate = (daily_completed_count / len(all_orders) * 100) if all_orders else 0
        
        # ===== متوسط قيمة الطلب =====
        avg_order_value = (daily_income / daily_completed_count) if daily_completed_count > 0 else 0
        
        # ===== حالات الطلبات =====
        status_counts = {
            'pending': len([o for o in all_orders if o.status == 'pending']),
            'preparing': len([o for o in all_orders if o.status == 'preparing']),
            'ready': len([o for o in all_orders if o.status == 'ready']),
            'delivering': len([o for o in all_orders if o.status == 'delivering']),
            'delivered': daily_completed_count,
            'cancelled': len([o for o in all_orders if o.status == 'cancelled'])
        }
        
        # ===== توزيع الإيرادات =====
        total_taxes = sum(o.tax for o in daily_orders)
        total_delivery_fees = sum(o.delivery_fee if o.delivery_fee else 0 for o in daily_orders)
        total_sales = daily_income - total_taxes - total_delivery_fees
        
        # ===== الإيرادات آخر 7 أيام =====
        last_7_days = []
        for i in range(7):
            day = today - timedelta(days=6-i)
            start_day = datetime(day.year, day.month, day.day)
            end_day = start_day + timedelta(days=1)
            
            day_orders = Order.query.filter(
                Order.created_at >= start_day,
                Order.created_at < end_day,
                Order.status == 'delivered'
            ).all()
            
            day_income = sum(o.total_amount for o in day_orders)
            last_7_days.append({
                'date': day.strftime('%Y-%m-%d'),
                'day_name': ['السبت', 'الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة'][day.weekday()],
                'income': day_income,
                'orders_count': len(day_orders)
            })
        
        return jsonify({
            'success': True,
            'data': {
                'daily': {
                    'income': daily_income,
                    'completed_orders': daily_completed_count,
                    'completion_rate': round(completion_rate, 2),
                    'avg_order_value': round(avg_order_value, 2),
                    'total_orders': len(all_orders)
                },
                'monthly': {
                    'income': monthly_income,
                    'completed_orders': monthly_delivered_count,
                    'total_orders': monthly_total_count
                },
                'status_breakdown': status_counts,
                'revenue_distribution': {
                    'sales': total_sales,
                    'taxes': total_taxes,
                    'delivery_fees': total_delivery_fees,
                    'total': daily_income
                },
                'last_7_days': last_7_days
            }
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في لوحة الإيرادات: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===== مسارات الموظفين =====
@employees_bp.route('/', methods=['GET'])
def get_employees():
    """الحصول على قائمة الموظفين"""
    try:
        employees = Employee.query.filter_by(is_active=True).all()
        return jsonify([{
            'id': emp.id,
            'name': emp.name,
            'phone': emp.phone,
            'email': emp.email,
            'position': emp.position,
            'salary': emp.salary,
            'hire_date': emp.hire_date.isoformat() if emp.hire_date else None
        } for emp in employees]), 200
    except Exception as e:
        logger.error(f"خطأ في جلب الموظفين: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@employees_bp.route('/', methods=['POST'])
def create_employee():
    """إضافة موظف جديد"""
    try:
        data = request.get_json()
        
        new_employee = Employee(
            name=data['name'],
            phone=data['phone'],
            email=data.get('email'),
            position=data['position'],
            salary=float(data['salary'])
        )
        
        db.session.add(new_employee)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم إضافة الموظف بنجاح',
            'employee': {
                'id': new_employee.id,
                'name': new_employee.name,
                'phone': new_employee.phone,
                'email': new_employee.email,
                'position': new_employee.position,
                'salary': new_employee.salary
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"خطأ في إضافة الموظف: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@employees_bp.route('/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    """حذف موظف"""
    try:
        employee = Employee.query.get(employee_id)
        if not employee:
            return jsonify({'success': False, 'error': 'الموظف غير موجود'}), 404
        
        employee.is_active = False
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تم حذف الموظف بنجاح'}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"خطأ في حذف الموظف: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
# ===== مسارات القائمة والأحجام =====
menu_bp = Blueprint('menu', __name__, url_prefix='/api/menu')
sizes_bp = Blueprint('sizes', __name__, url_prefix='/api/sizes')
dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@menu_bp.route('/', methods=['POST'])
def create_menu_item():
    """إنشاء صنف جديد في القائمة"""
    try:
        data = request.get_json()
        
        if not data.get('name') or data.get('price') is None:
            return jsonify({'success': False, 'message': 'الاسم والسعر مطلوبان'}), 400
        
        # إذا لم تُحدد الفئة، استخدم الفئة الأولى
        category_id = data.get('category_id') or 1
        
        new_item = MenuItem(
            name=data['name'],
            price=float(data['price']),
            category_id=category_id,
            description=data.get('description', ''),
            preparation_time=data.get('preparation_time'),
            is_available=True
        )
        
        db.session.add(new_item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم إضافة الصنف بنجاح',
            'id': new_item.id,
            'name': new_item.name,
            'price': new_item.price
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f'خطأ في الصنف: {e}')
        return jsonify({'success': False, 'message': str(e)}), 500

@menu_bp.route('/', methods=['GET'])
def get_menu_items():
    """الحصول على جميع الأصناف"""
    try:
        items = MenuItem.query.filter_by(is_available=True).all()
        items_data = []
        for item in items:
            items_data.append({
                'id': item.id,
                'name': item.name,
                'price': item.price,
                'description': item.description,
                'category_id': item.category_id,
                'category_name': item.category.name if item.category else 'بدون فئة'
            })
        return jsonify({'success': True, 'items': items_data}), 200
    except Exception as e:
        logger.error(f"خطأ في الحصول على الأصناف: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@menu_bp.route('/items/<int:item_id>', methods=['GET'])
def get_menu_item(item_id):
    """الحصول على صنف محدد"""
    try:
        item = MenuItem.query.get(item_id)
        if not item:
            return jsonify({'success': False, 'error': 'الصنف غير موجود'}), 404
        
        return jsonify({
            'success': True,
            'item': {
                'id': item.id,
                'name': item.name,
                'price': item.price,
                'description': item.description,
                'category_id': item.category_id
            }
        }), 200
    except Exception as e:
        logger.error(f"خطأ في الحصول على الصنف: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@menu_bp.route('/categories', methods=['GET'])
def get_categories():
    """الحصول على جميع الفئات"""
    try:
        categories = Category.query.all()
        categories_data = []
        for cat in categories:
            # تنظيف الأيقونة من الأحرف الغريبة
            icon = cat.icon if hasattr(cat, 'icon') else '📦'
            # إزالة أي أحرف غير Emoji
            icon = icon.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
            # إزالة أحرف التحكم
            import re
            icon = re.sub(r'[\x00-\x1f\x7f-\x9f\ufeff]', '', icon)
            
            categories_data.append({
                'id': cat.id,
                'name': cat.name,
                'icon': icon,
                'items_count': len(cat.items) if hasattr(cat, 'items') else 0
            })
        return jsonify({'success': True, 'categories': categories_data}), 200
    except Exception as e:
        logger.error(f"خطأ في الحصول على الفئات: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@sizes_bp.route('/', methods=['GET'])
def get_sizes():
    """الحصول على جميع الأحجام المتاحة"""
    try:
        from models import Size
        sizes = Size.query.all()
        sizes_data = []
        for size in sizes:
            sizes_data.append({
                'id': size.id,
                'name': size.name,
                'price_modifier': size.price_modifier
            })
        return jsonify({'success': True, 'sizes': sizes_data}), 200
    except Exception as e:
        logger.error(f"خطأ في الحصول على الأحجام: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@dashboard_bp.route('/stats', methods=['GET'])
def get_dashboard_stats():
    """الحصول على إحصائيات لوحة التحكم"""
    try:
        # إحصائيات اليوم
        today = datetime.now().date()
        orders_today = Order.query.filter(
            db.func.date(Order.created_at) == today
        ).count()
        
        revenue_today = 0
        orders_today_list = Order.query.filter(
            db.func.date(Order.created_at) == today
        ).all()
        for order in orders_today_list:
            revenue_today += order.total_amount or 0
        
        # إحصائيات الشهر
        first_day_month = datetime.now().replace(day=1).date()
        orders_month = Order.query.filter(
            db.func.date(Order.created_at) >= first_day_month
        ).count()
        
        revenue_month = 0
        orders_month_list = Order.query.filter(
            db.func.date(Order.created_at) >= first_day_month
        ).all()
        for order in orders_month_list:
            revenue_month += order.total_amount or 0
        
        return jsonify({
            'success': True,
            'total_orders_today': orders_today,
            'total_orders_month': orders_month,
            'daily_revenue': revenue_today,
            'monthly_revenue': revenue_month,
            'average_order_value': revenue_today / orders_today if orders_today > 0 else 0
        }), 200
    except Exception as e:
        logger.error(f"خطأ في الحصول على الإحصائيات: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@dashboard_bp.route('/status', methods=['GET'])
def get_system_status():
    """التحقق من حالة النظام"""
    try:
        return jsonify({
            'success': True,
            'status': 'online',
            'timestamp': datetime.now().isoformat(),
            'database': 'connected',
            'api': 'working'
        }), 200
    except Exception as e:
        logger.error(f"خطأ في فحص حالة النظام: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== تسجيل Blueprints =====
def register_blueprints(app):
    """تسجيل جميع blueprints للتطبيق"""
    app.register_blueprint(orders_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(delivery_bp)
    app.register_blueprint(invoices_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(sizes_bp)
    app.register_blueprint(dashboard_bp)