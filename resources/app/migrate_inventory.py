"""
تحديث قاعدة البيانات - جعل المخزون مستقل عن قائمة الطعام
Database Migration - Make inventory independent from menu items
"""
import sys
import os

# إضافة المسار الحالي
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# استيراد التطبيق
from run_app import app
from app import db
from sqlalchemy import inspect, text

def migrate_inventory():
    """تحديث جدول المخزون ليصبح مستقل تماماً"""
    with app.app_context():
        try:
            inspector = inspect(db.engine)
            
            # التحقق من وجود الجدول
            if 'inventory_items' not in inspector.get_table_names():
                print("⚠️  جدول المخزون غير موجود - سيتم إنشاؤه تلقائياً")
                db.create_all()
                print("✅ تم إنشاء جدول المخزون بنجاح!")
                return
            
            columns = [col['name'] for col in inspector.get_columns('inventory_items')]
            print(f"📋 الأعمدة الموجودة: {', '.join(columns)}\n")
            
            needs_migration = False
            
            # التحقق من الهيكل الجديد
            required_columns = {
                'name': 'VARCHAR(100) NOT NULL',
                'quantity': 'FLOAT NOT NULL DEFAULT 0',
                'unit': 'VARCHAR(20) NOT NULL',
                'minimum_level': 'FLOAT DEFAULT 5',
                'category': 'VARCHAR(50) DEFAULT \'عام\'',
                'price': 'FLOAT DEFAULT 0',
                'last_updated': 'DATETIME DEFAULT CURRENT_TIMESTAMP'
            }
            
            # إضافة الأعمدة المفقودة
            with db.engine.connect() as conn:
                for col_name, col_type in required_columns.items():
                    if col_name not in columns:
                        print(f"🔄 إضافة عمود: {col_name}...")
                        try:
                            conn.execute(text(f"ALTER TABLE inventory_items ADD COLUMN {col_name} {col_type}"))
                            conn.commit()
                            needs_migration = True
                            print(f"✅ تمت إضافة {col_name}")
                        except Exception as e:
                            print(f"⚠️  خطأ في إضافة {col_name}: {e}")
                
                # تحديث البيانات الموجودة إذا لزم الأمر
                if needs_migration:
                    print("\n🔄 تحديث البيانات الموجودة...")
                    
                    # تعيين قيم افتراضية للبيانات القديمة
                    conn.execute(text("""
                        UPDATE inventory_items 
                        SET name = COALESCE(name, 'مادة ' || id),
                            quantity = COALESCE(quantity, 0),
                            unit = COALESCE(unit, 'عدد'),
                            minimum_level = COALESCE(minimum_level, 5),
                            category = COALESCE(category, 'عام'),
                            price = COALESCE(price, 0)
                        WHERE name IS NULL OR quantity IS NULL OR unit IS NULL
                    """))
                    conn.commit()
                    print("✅ تم تحديث البيانات الموجودة")
                
                # حذف عمود menu_item_id إذا كان موجوداً (اختياري - SQLite لا يدعم DROP COLUMN)
                if 'menu_item_id' in columns:
                    print("\n⚠️  تحذير: عمود menu_item_id موجود ولكن لم يتم حذفه")
                    print("📌 المخزون الآن مستقل ولا يستخدم هذا العمود")
            
            print("\n" + "="*50)
            print("✅ اكتملت عملية الترحيل بنجاح!")
            print("📌 المخزون الآن مستقل تماماً عن قائمة الطعام")
            print("="*50)
            
        except Exception as e:
            print(f"\n❌ خطأ في الترحيل: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

def reset_inventory():
    """إعادة إنشاء جدول المخزون من الصفر"""
    with app.app_context():
        try:
            print("⚠️  تحذير: سيتم حذف جميع بيانات المخزون!")
            confirm = input("هل أنت متأكد؟ (yes/no): ")
            
            if confirm.lower() != 'yes':
                print("❌ تم إلغاء العملية")
                return
            
            with db.engine.connect() as conn:
                # حذف الجدول القديم
                conn.execute(text("DROP TABLE IF EXISTS inventory_items"))
                conn.execute(text("DROP TABLE IF EXISTS inventory_logs"))
                conn.commit()
                print("✅ تم حذف الجداول القديمة")
            
            # إنشاء الجداول الجديدة
            db.create_all()
            print("✅ تم إنشاء جدول المخزون الجديد بنجاح!")
            print("📌 المخزون الآن مستقل تماماً عن قائمة الطعام")
            
        except Exception as e:
            print(f"❌ خطأ: {e}")
            db.session.rollback()

def check_inventory_structure():
    """التحقق من هيكل جدول المخزون"""
    with app.app_context():
        try:
            inspector = inspect(db.engine)
            
            if 'inventory_items' not in inspector.get_table_names():
                print("❌ جدول المخزون غير موجود")
                return
            
            print("\n" + "="*50)
            print("📋 هيكل جدول المخزون:")
            print("="*50)
            
            columns = inspector.get_columns('inventory_items')
            for col in columns:
                nullable = "NULL" if col['nullable'] else "NOT NULL"
                default = f" DEFAULT {col.get('default', 'None')}" if col.get('default') else ""
                print(f"  • {col['name']:<20} {col['type']!s:<15} {nullable}{default}")
            
            # عرض عدد السجلات
            with db.engine.connect() as conn:
                result = conn.execute(text("SELECT COUNT(*) as count FROM inventory_items"))
                count = result.fetchone()[0]
                print(f"\n📊 عدد العناصر في المخزون: {count}")
            
            print("="*50 + "\n")
            
        except Exception as e:
            print(f"❌ خطأ: {e}")

if __name__ == '__main__':
    import sys
    
    print("\n" + "="*50)
    print("🔧 أداة إدارة قاعدة بيانات المخزون")
    print("="*50 + "\n")
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'migrate':
            migrate_inventory()
        elif command == 'reset':
            reset_inventory()
        elif command == 'check':
            check_inventory_structure()
        else:
            print(f"❌ أمر غير معروف: {command}")
            print("\nالأوامر المتاحة:")
            print("  python migrate_inventory.py migrate  - تحديث الجدول")
            print("  python migrate_inventory.py reset    - إعادة إنشاء الجدول")
            print("  python migrate_inventory.py check    - التحقق من الهيكل")
    else:
        # تشغيل الترحيل افتراضياً
        migrate_inventory()
