# ===== تحسينات وأدوات قاعدة بيانات SQLite =====
import sqlite3
import os
from datetime import datetime

class SQLiteOptimizer:
    """فئة لتحسين أداء قاعدة بيانات SQLite"""
    
    def __init__(self, db_path='instance/restaurant.db'):
        self.db_path = db_path
    
    def optimize(self):
        """تحسين قاعدة البيانات"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        print("🔧 بدء تحسين قاعدة البيانات...")
        
        # 1. VACUUM - إعادة بناء قاعدة البيانات وتقليل حجمها
        print("📦 تنظيف وضغط قاعدة البيانات...")
        cursor.execute("VACUUM")
        
        # 2. ANALYZE - تحديث إحصائيات الجداول للاستعلامات الأسرع
        print("📊 تحديث إحصائيات الجداول...")
        cursor.execute("ANALYZE")
        
        # 3. إنشاء فهارس للأعمدة الأكثر استخداماً
        print("🔍 إنشاء الفهارس...")
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status)",
            "CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at)",
            "CREATE INDEX IF NOT EXISTS idx_orders_employee_id ON orders(employee_id)",
            "CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id)",
            "CREATE INDEX IF NOT EXISTS idx_order_items_menu_item_id ON order_items(menu_item_id)",
            "CREATE INDEX IF NOT EXISTS idx_inventory_quantity ON inventory_items(quantity)",
            "CREATE INDEX IF NOT EXISTS idx_employees_active ON employees(is_active)",
            "CREATE INDEX IF NOT EXISTS idx_deliveries_status ON deliveries(status)",
        ]
        
        for index_sql in indexes:
            try:
                cursor.execute(index_sql)
                print(f"  ✓ {index_sql.split('idx_')[1].split(' ')[0]}")
            except Exception as e:
                print(f"  ✗ خطأ: {e}")
        
        conn.commit()
        conn.close()
        
        print("✅ اكتمل تحسين قاعدة البيانات بنجاح!")
    
    def backup(self, backup_path=None):
        """نسخ احتياطي لقاعدة البيانات"""
        if backup_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = f'backups/restaurant_backup_{timestamp}.db'
        
        # إنشاء مجلد النسخ الاحتياطية
        os.makedirs('backups', exist_ok=True)
        
        print(f"💾 إنشاء نسخة احتياطية...")
        
        # نسخ قاعدة البيانات
        source_conn = sqlite3.connect(self.db_path)
        backup_conn = sqlite3.connect(backup_path)
        
        source_conn.backup(backup_conn)
        
        source_conn.close()
        backup_conn.close()
        
        print(f"✅ تم إنشاء النسخة الاحتياطية: {backup_path}")
        return backup_path
    
    def get_database_info(self):
        """الحصول على معلومات قاعدة البيانات"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # حجم الملف
        file_size = os.path.getsize(self.db_path) / 1024  # KB
        
        # عدد الجداول
        cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
        table_count = cursor.fetchone()[0]
        
        # قائمة الجداول وعدد الصفوف
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        table_info = {}
        total_rows = 0
        
        for table in tables:
            table_name = table[0]
            if table_name != 'sqlite_sequence':
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]
                table_info[table_name] = row_count
                total_rows += row_count
        
        # الفهارس
        cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='index'")
        index_count = cursor.fetchone()[0]
        
        conn.close()
        
        info = {
            'file_size_kb': round(file_size, 2),
            'file_size_mb': round(file_size / 1024, 2),
            'total_tables': table_count,
            'total_rows': total_rows,
            'total_indexes': index_count,
            'tables': table_info
        }
        
        return info
    
    def check_integrity(self):
        """فحص سلامة قاعدة البيانات"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        print("🔍 فحص سلامة قاعدة البيانات...")
        
        cursor.execute("PRAGMA integrity_check")
        result = cursor.fetchone()[0]
        
        conn.close()
        
        if result == 'ok':
            print("✅ قاعدة البيانات سليمة!")
            return True
        else:
            print(f"⚠️ تحذير: {result}")
            return False
    
    def enable_foreign_keys(self):
        """تفعيل القيود الخارجية (Foreign Keys)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # التحقق من التفعيل
        cursor.execute("PRAGMA foreign_keys")
        status = cursor.fetchone()[0]
        
        conn.close()
        
        if status == 1:
            print("✅ تم تفعيل القيود الخارجية")
            return True
        else:
            print("⚠️ فشل تفعيل القيود الخارجية")
            return False

def run_maintenance():
    """تشغيل الصيانة الدورية"""
    optimizer = SQLiteOptimizer()
    
    print("\n" + "="*50)
    print("🛠️  صيانة قاعدة بيانات نظام المطعم")
    print("="*50 + "\n")
    
    # معلومات قبل التحسين
    print("📊 معلومات قاعدة البيانات:")
    info = optimizer.get_database_info()
    print(f"  • الحجم: {info['file_size_mb']} MB")
    print(f"  • عدد الجداول: {info['total_tables']}")
    print(f"  • إجمالي الصفوف: {info['total_rows']}")
    print(f"  • عدد الفهارس: {info['total_indexes']}")
    print()
    
    # فحص السلامة
    optimizer.check_integrity()
    print()
    
    # تفعيل القيود الخارجية
    optimizer.enable_foreign_keys()
    print()
    
    # نسخ احتياطي
    optimizer.backup()
    print()
    
    # تحسين
    optimizer.optimize()
    print()
    
    # معلومات بعد التحسين
    print("📊 معلومات بعد التحسين:")
    info_after = optimizer.get_database_info()
    print(f"  • الحجم: {info_after['file_size_mb']} MB")
    saved_space = info['file_size_mb'] - info_after['file_size_mb']
    if saved_space > 0:
        print(f"  • المساحة الموفرة: {round(saved_space, 2)} MB")
    print()
    
    print("="*50)
    print("✅ اكتملت الصيانة بنجاح!")
    print("="*50)

if __name__ == '__main__':
    run_maintenance()
