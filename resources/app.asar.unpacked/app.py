# ===== التطبيق الرئيسي لنظام إدارة المطعم =====
import sys
import logging
import os
from logging.handlers import RotatingFileHandler
from io import TextIOWrapper
import codecs

# إعداد UTF-8 للـ stdout
if sys.stdout.encoding != 'utf-8':
    sys.stdout = TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# إعداد التسجيل مع UTF-8
class UTF8StreamHandler(logging.StreamHandler):
    def emit(self, record):
        try:
            msg = self.format(record)
            msg = msg.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
            stream = self.stream
            stream.write(msg + self.terminator)
            stream.flush()
        except Exception:
            self.handleError(record)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        UTF8StreamHandler(sys.stdout),
        RotatingFileHandler('app.log', maxBytes=10485760, backupCount=10, encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

try:
    from flask import Flask, jsonify, render_template, send_from_directory, request
    from flask_cors import CORS
    from dotenv import load_dotenv
    import os
    from models import db, Category, MenuItem, Employee, Table, InventoryItem, SystemSettings, Size
    from routes import (orders_bp, inventory_bp, delivery_bp, invoices_bp, settings_bp, 
                        reports_bp, customers_bp, analytics_bp, employees_bp, menu_bp, sizes_bp, dashboard_bp)
    from error_handlers import register_error_handlers
    from datetime import datetime
    
    logger.info("✓ تم استيراد جميع المكتبات بنجاح")
except ImportError as e:
    logger.error(f"✗ فشل استيراد المكتبات: {str(e)}")
    sys.exit(1)

# تحميل متغيرات البيئة من ملف .env
load_dotenv()

def create_app():
    """
    دالة إنشاء التطبيق الرئيسي
    هذه الدالة تقوم بـ:
    1. إنشاء تطبيق Flask
    2. تهيئة قاعدة البيانات
    3. تسجيل جميع المسارات (API)
    """
    
    # إنشاء كائن التطبيق
    app = Flask(__name__, template_folder='templates', static_folder='static')
    
    # ===== إعدادات التطبيق =====
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///restaurant.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['JSON_SORT_KEYS'] = False
    
    # تفعيل CORS (السماح بطلبات من مصادر مختلفة)
    CORS(app)
    
    # تهيئة قاعدة البيانات
    db.init_app(app)
    
    # إنشاء جداول قاعدة البيانات وإدراج البيانات الافتراضية
    with app.app_context():
        db.create_all()
        init_database()
    
    # تسجيل معالجات الأخطاء
    register_error_handlers(app)
    
    # ===== تسجيل المسارات الأساسية =====
    
    # مسارات الصفحات الثابتة
    @app.route('/')
    def index():
        """الصفحة الرئيسية للتطبيق"""
        return render_template('index.html')
    
    # مسارات ملفات CSS و JS
    @app.route('/static/<path:filename>')
    def static_files(filename):
        """خدمة الملفات الثابتة (CSS, JS, etc)"""
        return send_from_directory('static', filename)
    
    # تسجيل جميع مسارات API (Blueprint)
    app.register_blueprint(orders_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(delivery_bp)
    app.register_blueprint(invoices_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(sizes_bp)
    app.register_blueprint(dashboard_bp)
    
    # ===== مسارات إضافية =====
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """التحقق من صحة النظام"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'message': 'نظام إدارة المطعم يعمل بشكل صحيح'
        }), 200
    
    @app.route('/api/dashboard/stats', methods=['GET'])
    def dashboard_stats():
        """إحصائيات لوحة التحكم اليومية مع تفاصيل شاملة"""
        from models import Order
        from sqlalchemy import extract, func
        
        # الحصول على الطلبات الصادرة اليوم
        orders_today = Order.query.filter(
            db.func.date(Order.created_at) == datetime.now().date()
        ).all()
        
        # حساب طلبات الشهر الحالي
        current_month = datetime.now().month
        current_year = datetime.now().year
        orders_this_month = Order.query.filter(
            extract('month', Order.created_at) == current_month,
            extract('year', Order.created_at) == current_year
        ).all()
        
        # حساب الإيرادات
        total_revenue_today = sum(o.total_amount for o in orders_today)
        total_revenue_month = sum(o.total_amount for o in orders_this_month)
        completed_revenue_today = sum(o.total_amount for o in orders_today if o.status == 'delivered')
        completed_revenue_month = sum(o.total_amount for o in orders_this_month if o.status == 'delivered')
        
        # حساب الإحصائيات لكل حالة
        pending_orders = len([o for o in orders_today if o.status == 'pending'])
        preparing_orders = len([o for o in orders_today if o.status == 'preparing'])
        ready_orders = len([o for o in orders_today if o.status == 'ready'])
        delivering_orders = len([o for o in orders_today if o.status == 'delivering'])
        delivered_orders = len([o for o in orders_today if o.status == 'delivered'])
        cancelled_orders = len([o for o in orders_today if o.status == 'cancelled'])
        
        stats = {
            'total_orders_today': len(orders_today),
            'total_orders_month': len(orders_this_month),
            'total_revenue_today': total_revenue_today,
            'total_revenue_month': total_revenue_month,
            'completed_revenue': completed_revenue_today,
            'completed_revenue_month': completed_revenue_month,
            'pending_orders': pending_orders,
            'preparing_orders': preparing_orders,
            'ready_orders': ready_orders,
            'delivering_orders': delivering_orders,
            'delivered_orders': delivered_orders,
            'cancelled_orders': cancelled_orders,
            'active_orders': pending_orders + preparing_orders + ready_orders + delivering_orders,
            'average_order_value': total_revenue_today / len(orders_today) if orders_today else 0,
            'completion_rate': (delivered_orders / len(orders_today) * 100) if orders_today else 0
        }
        
        return jsonify(stats), 200
    
    @app.route('/api/menu', methods=['GET', 'POST'])
    def menu_operations():
        """الحصول على قائمة الطعام أو إضافة صنف جديد"""
        if request.method == 'GET':
            try:
                category_id = request.args.get('category_id', None, type=int)
                
                # بناء الاستعلام
                query = MenuItem.query.filter_by(is_available=True)
                if category_id:
                    query = query.filter_by(category_id=category_id)
                
                items = query.all()
                
                # تجميع البيانات
                data = [{
                    'id': item.id,
                    'name': item.name,
                    'description': item.description,
                    'price': item.price,
                    'category': item.category.name,
                    'preparation_time': item.preparation_time,
                    'in_stock': True  # المخزون الآن مستقل، افتراضياً كل الأصناف متوفرة
                } for item in items]
                
                return jsonify(data), 200
            except Exception as e:
                app.logger.error(f"خطأ في تحميل القائمة: {e}")
                return jsonify({'error': 'فشل تحميل القائمة', 'success': False}), 500
        
        elif request.method == 'POST':
            """إضافة صنف جديد"""
            data = request.get_json()
            
            try:
                # التحقق من وجود البيانات المطلوبة
                if not data.get('name'):
                    return jsonify({'success': False, 'error': 'اسم الصنف مطلوب'}), 400
                if not data.get('category'):
                    return jsonify({'success': False, 'error': 'الفئة مطلوبة'}), 400
                if not data.get('price'):
                    return jsonify({'success': False, 'error': 'السعر مطلوب'}), 400
                
                # البحث عن الفئة
                category = Category.query.filter_by(name=data.get('category')).first()
                if not category:
                    return jsonify({
                        'success': False, 
                        'error': f'الفئة "{data.get("category")}" غير موجودة. الفئات المتاحة: مقبلات, سلطات, شاورما, مشويات, برجر, بيتزا, معجنات, مشروبات, حلويات'
                    }), 400
                
                # إنشاء صنف جديد
                new_item = MenuItem(
                    name=data.get('name'),
                    description=data.get('description', ''),
                    price=float(data.get('price')),
                    category_id=category.id,
                    preparation_time=data.get('preparation_time', 15),
                    is_available=True
                )
                
                db.session.add(new_item)
                db.session.commit()
                
                logger.info(f"✅ تم إضافة صنن: {new_item.name} - {category.name}")
                
                return jsonify({
                    'success': True,
                    'message': 'تم إضافة الصنف بنجاح',
                    'id': new_item.id
                }), 201
            except ValueError as e:
                db.session.rollback()
                return jsonify({'success': False, 'error': 'السعر غير صحيح'}), 400
            except Exception as e:
                db.session.rollback()
                logger.error(f"❌ خطأ في إضافة صنف: {str(e)}")
                return jsonify({'success': False, 'error': f'حدث خطأ: {str(e)}'}), 400
    
    @app.route('/api/menu/<int:item_id>', methods=['PUT', 'DELETE'])
    def menu_item_operations(item_id):
        """تعديل أو حذف صنف"""
        item = MenuItem.query.get(item_id)
        if not item:
            return jsonify({'error': 'الصنف غير موجود'}), 404
        
        if request.method == 'PUT':
            """تحديث سعر الصنف"""
            data = request.get_json()
            try:
                if 'price' in data:
                    item.price = float(data['price'])
                if 'name' in data:
                    item.name = data['name']
                if 'description' in data:
                    item.description = data['description']
                
                db.session.commit()
                return jsonify({'message': 'تم تحديث الصنف بنجاح'}), 200
            except Exception as e:
                db.session.rollback()
                return jsonify({'error': str(e)}), 400
        
        elif request.method == 'DELETE':
            """حذف صنف"""
            try:
                # التحقق من عدم وجود طلبات مرتبطة بهذا الصنف
                if hasattr(item, 'order_items') and len(item.order_items) > 0:
                    return jsonify({
                        'success': False,
                        'error': 'لا يمكن حذف الصنف لوجود طلبات مرتبطة به'
                    }), 400
                
                db.session.delete(item)
                db.session.commit()
                return jsonify({
                    'success': True,
                    'message': 'تم حذف الصنف بنجاح'
                }), 200
            except Exception as e:
                db.session.rollback()
                logger.error(f"خطأ في حذف الصنف {item_id}: {str(e)}")
                return jsonify({
                    'success': False,
                    'error': f'فشل حذف الصنف: {str(e)}'
                }), 400
    
    @app.route('/api/categories', methods=['GET'])
    def get_categories():
        """الحصول على فئات القائمة"""
        categories = Category.query.all()
        data = [{
            'id': c.id,
            'name': c.name,
            'description': c.description,
            'icon': c.icon,
            'items_count': len(c.items)
        } for c in categories]
        return jsonify(data), 200
    
    @app.route('/api/tables', methods=['GET'])
    def get_tables():
        """الحصول على قائمة الطاولات"""
        tables = Table.query.all()
        data = [{
            'id': t.id,
            'table_number': t.table_number,
            'capacity': t.capacity,
            'is_available': t.is_available,
            'location': t.location
        } for t in tables]
        return jsonify(data), 200
    
    @app.route('/api/employees', methods=['GET', 'POST'])
    def employees_operations():
        """الحصول على قائمة الموظفين أو إضافة موظف جديد"""
        if request.method == 'GET':
            position = request.args.get('position', None)
            
            # بناء الاستعلام للموظفين الفعالين فقط
            query = Employee.query.filter_by(is_active=True)
            if position:
                query = query.filter_by(position=position)
            
            employees = query.all()
            data = [{
                'id': e.id,
                'name': e.name,
                'phone': e.phone,
                'position': e.position,
                'email': e.email
            } for e in employees]
            
            return jsonify(data), 200
        
        elif request.method == 'POST':
            """إضافة موظف جديد"""
            data = request.get_json()
            
            try:
                new_employee = Employee(
                    name=data.get('name'),
                    position=data.get('position'),
                    email=data.get('email'),
                    phone=data.get('phone'),
                    salary=float(data.get('salary', 0)),
                    is_active=True
                )
                
                db.session.add(new_employee)
                db.session.commit()
                
                return jsonify({
                    'message': 'تم إضافة الموظف بنجاح',
                    'id': new_employee.id
                }), 201
            except Exception as e:
                db.session.rollback()
                return jsonify({'error': str(e)}), 400
    
    @app.route('/api/employees/<int:employee_id>', methods=['DELETE'])
    def delete_employee(employee_id):
        """حذف موظف"""
        employee = Employee.query.get(employee_id)
        if not employee:
            return jsonify({'error': 'الموظف غير موجود'}), 404
        
        try:
            db.session.delete(employee)
            db.session.commit()
            return jsonify({'message': 'تم حذف الموظف بنجاح'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    # معالج الأخطاء العام
    @app.errorhandler(400)
    def bad_request(error):
        """معالج خطأ 400 - طلب سيء"""
        logger.warning(f"Bad request: {str(error)}")
        return jsonify({
            'error': 'طلب غير صحيح',
            'message': str(error),
            'status': 400
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        """معالج خطأ 404 - الصفحة غير موجودة"""
        logger.warning(f"Not found: {request.path}")
        return jsonify({
            'error': 'الصفحة أو المورد غير موجود',
            'path': request.path,
            'status': 404
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """معالج خطأ 500 - خطأ في الخادم"""
        logger.error(f"Internal server error: {str(error)}", exc_info=True)
        try:
            db.session.rollback()
        except Exception as e:
            logger.error(f"Failed to rollback database: {str(e)}")
        
        return jsonify({
            'error': 'حدث خطأ في الخادم',
            'message': 'يرجى المحاولة لاحقاً',
            'status': 500
        }), 500
    
    @app.before_request
    def before_request():
        """معالج يعمل قبل كل طلب"""
        logger.info(f"{request.method} {request.path}")
    
    @app.after_request
    def after_request(response):
        """معالج يعمل بعد كل طلب"""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response
    
    return app

def init_database():
    """
    تهيئة قاعدة البيانات بالبيانات الافتراضية
    14 صنف جديد مع 40+ منتج
    """
    # التحقق من وجود البيانات الجديدة (14 فئة)
    if Category.query.count() >= 14:
        return
    
    # حذف البيانات القديمة
    MenuItem.query.delete()
    Category.query.delete()
    db.session.commit()
    
    # ===== إضافة الفئات الـ 14 الجديدة =====
    categories_data = [
        {'name': 'الفطير الحادق', 'description': 'فطائر حادقة لذيذة', 'icon': '🥐'},
        {'name': 'الفطير الحلو', 'description': 'فطائر حلوة شهية', 'icon': '🥐'},
        {'name': 'الفطير المكس', 'description': 'فطائر مختلطة', 'icon': '🥐'},
        {'name': 'المقبلات', 'description': 'مقبلات متنوعة', 'icon': '🥗'},
        {'name': 'الحواوشي', 'description': 'حواوشي لذيذة', 'icon': '🥖'},
        {'name': 'السندوتشات السوري', 'description': 'سندوتشات سورية أصلية', 'icon': '🥪'},
        {'name': 'البيتزا الايطالي', 'description': 'بيتزا ايطالية فاخرة', 'icon': '🍕'},
        {'name': 'البيتزا المكس', 'description': 'بيتزا مختلطة', 'icon': '🍕'},
        {'name': 'الكريب', 'description': 'كريب فرنسي', 'icon': '🥞'},
        {'name': 'الكريب المكس', 'description': 'كريب مختلط', 'icon': '🥞'},
        {'name': 'المكرونات الايطالي', 'description': 'مكرونات ايطالية أصلية', 'icon': '🍝'},
        {'name': 'المكرونات المكس', 'description': 'مكرونات مختلطة', 'icon': '🍝'},
        {'name': 'الحرش', 'description': 'حرش مصري تقليدي', 'icon': '🌮'},
        {'name': 'المشاوي', 'description': 'مشاوي لذيذة', 'icon': '🍗'}
    ]
    
    categories = {}
    for cat_data in categories_data:
        cat = Category(**cat_data)
        db.session.add(cat)
        categories[cat_data['name']] = cat
    
    db.session.flush()
    
    # ===== إضافة عناصر القائمة =====
    menu_items_data = [
        # الفطير الحادق
        {'name': 'فطير جبن حادق', 'category': 'الفطير الحادق', 'price': 30},
        {'name': 'فطير سجق حادق', 'category': 'الفطير الحادق', 'price': 35},
        {'name': 'فطير لحم حادق', 'category': 'الفطير الحادق', 'price': 40},
        # الفطير الحلو
        {'name': 'فطير عسل وجبن', 'category': 'الفطير الحلو', 'price': 25},
        {'name': 'فطير شوكولاتة', 'category': 'الفطير الحلو', 'price': 30},
        {'name': 'فطير جوز الهند', 'category': 'الفطير الحلو', 'price': 28},
        # الفطير المكس
        {'name': 'فطير مكس', 'category': 'الفطير المكس', 'price': 45},
        # المقبلات
        {'name': 'حمص فاخر', 'category': 'المقبلات', 'price': 20},
        {'name': 'باذنجان بالزيت', 'category': 'المقبلات', 'price': 25},
        # الحواوشي
        {'name': 'حاوشي جبن', 'category': 'الحواوشي', 'price': 30},
        {'name': 'حاوشي لحم', 'category': 'الحواوشي', 'price': 35},
        # السندوتشات السوري
        {'name': 'سندوتش فلافل', 'category': 'السندوتشات السوري', 'price': 20},
        {'name': 'سندوتش حمص', 'category': 'السندوتشات السوري', 'price': 22},
        # البيتزا الايطالي
        {'name': 'بيتزا مارجريتا', 'category': 'البيتزا الايطالي', 'price': 50},
        {'name': 'بيتزا مشروم', 'category': 'البيتزا الايطالي', 'price': 55},
        # البيتزا المكس
        {'name': 'بيتزا مكس لحم', 'category': 'البيتزا المكس', 'price': 60},
        # الكريب
        {'name': 'كريب بالجبن', 'category': 'الكريب', 'price': 35},
        {'name': 'كريب بالدجاج', 'category': 'الكريب', 'price': 40},
        # الكريب المكس
        {'name': 'كريب مكس', 'category': 'الكريب المكس', 'price': 45},
        # المكرونات الايطالي
        {'name': 'باستا الفيتوتشيني', 'category': 'المكرونات الايطالي', 'price': 50},
        {'name': 'باستا بولونيز', 'category': 'المكرونات الايطالي', 'price': 55},
        # المكرونات المكس
        {'name': 'باستا مكس', 'category': 'المكرونات المكس', 'price': 60},
        # الحرش
        {'name': 'حرش مصري', 'category': 'الحرش', 'price': 30},
        {'name': 'حرش بالجبن', 'category': 'الحرش', 'price': 35},
        # المشاوي
        {'name': 'دجاج مشوي', 'category': 'المشاوي', 'price': 60},
        {'name': 'لحم مشوي', 'category': 'المشاوي', 'price': 70},
        {'name': 'كبدة مشويه', 'category': 'المشاوي', 'price': 55}
    ]
    
    for item_data in menu_items_data:
        category_name = item_data.pop('category')
        if category_name in categories:
            item = MenuItem(
                name=item_data['name'],
                price=item_data['price'],
                category_id=categories[category_name].id,
                preparation_time=20
            )
            db.session.add(item)
    
    db.session.flush()
    
    # ===== إضافة الأحجام =====
    for size_name, modifier in [('صغير', -5), ('متوسط', 0), ('كبير', 5)]:
        from models import Size
        size = Size(name=size_name, price_modifier=modifier)
        db.session.add(size)
    
    # حفظ جميع التغييرات
    db.session.commit()


if __name__ == '__main__':
    # إنشاء التطبيق
    from flask import request
    app = create_app()
    
    # تشغيل الخادم على المنفذ 5000
    print("""
    ╔════════════════════════════════════════════════╗
    ║   🍽️  نظام إدارة المطعم المتكامل              ║
    ║   🚀 التطبيق جاهز للتشغيل                      ║
    ║   📱 الرابط: http://localhost:5001            ║
    ╰════════════════════════════════════════════════╯
    """)
    
    app.run(debug=True, host='0.0.0.0', port=5001)
