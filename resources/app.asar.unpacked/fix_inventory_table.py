"""
إصلاح جدول المخزون - إزالة عمود menu_item_id
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run_app import app
from app import db
from sqlalchemy import text

def fix_inventory_table():
    """إنشاء جدول مخزون جديد بدون menu_item_id"""
    with app.app_context():
        try:
            with db.engine.connect() as conn:
                # حفظ البيانات الموجودة
                print("📦 حفظ البيانات الموجودة...")
                result = conn.execute(text("""
                    SELECT id, name, quantity, unit, minimum_level, category, price, last_updated
                    FROM inventory_items
                """))
                old_data = result.fetchall()
                print(f"✅ تم العثور على {len(old_data)} عنصر")
                
                # حذف الجدول القديم
                print("\n🗑️  حذف الجدول القديم...")
                conn.execute(text("DROP TABLE IF EXISTS inventory_items"))
                conn.commit()
                
                # إنشاء جدول جديد
                print("🔨 إنشاء جدول جديد...")
                conn.execute(text("""
                    CREATE TABLE inventory_items (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name VARCHAR(100) NOT NULL,
                        quantity FLOAT NOT NULL DEFAULT 0,
                        unit VARCHAR(20) NOT NULL,
                        minimum_level FLOAT DEFAULT 5,
                        category VARCHAR(50) DEFAULT 'عام',
                        price FLOAT DEFAULT 0,
                        last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                conn.commit()
                print("✅ تم إنشاء الجدول الجديد")
                
                # استعادة البيانات
                if old_data:
                    print(f"\n📥 استعادة {len(old_data)} عنصر...")
                    for row in old_data:
                        conn.execute(text("""
                            INSERT INTO inventory_items 
                            (id, name, quantity, unit, minimum_level, category, price, last_updated)
                            VALUES (:id, :name, :quantity, :unit, :minimum_level, :category, :price, :last_updated)
                        """), {
                            'id': row[0],
                            'name': row[1] or f'مادة {row[0]}',
                            'quantity': row[2] or 0,
                            'unit': row[3] or 'عدد',
                            'minimum_level': row[4] or 5,
                            'category': row[5] or 'عام',
                            'price': row[6] or 0,
                            'last_updated': row[7]
                        })
                    conn.commit()
                    print("✅ تمت استعادة البيانات")
                
                print("\n" + "="*50)
                print("✅ تم إصلاح جدول المخزون بنجاح!")
                print("📌 الآن يمكنك إضافة عناصر جديدة بدون مشاكل")
                print("="*50)
                
        except Exception as e:
            print(f"\n❌ خطأ: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

if __name__ == '__main__':
    fix_inventory_table()
