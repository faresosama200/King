#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
سكريبت إعادة تعيين قاعدة البيانات
هذا السكريبت يحذف قاعدة البيانات القديمة وينشئ جديدة
"""

import os
import sys

# اضافة المسار الحالي
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# التأكد من استخدام UTF-8
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from app import create_app, db
    
    def reset_database():
        """اعادة تعيين قاعدة البيانات"""
        print("\n" + "="*50)
        print("إعادة تعيين قاعدة البيانات")
        print("="*50 + "\n")
        
        app = create_app()
        
        with app.app_context():
            try:
                # حذف ملف قاعدة البيانات القديم
                db_file = 'instance/restaurant.db'
                if os.path.exists(db_file):
                    print("❌ حذف قاعدة البيانات القديمة...")
                    os.remove(db_file)
                    print("   ✓ تم الحذف")
                
                # إنشاء جديد
                print("\n✅ إنشاء جداول جديدة...")
                db.create_all()
                print("   ✓ تم الإنشاء")
                
                print("\n✨ تم تعيين قاعدة البيانات بنجاح!")
                print("🚀 يمكنك الآن تشغيل التطبيق\n")
                
            except Exception as e:
                print(f"\n❌ خطأ: {str(e)}")
                return False
        
        return True
    
    if __name__ == '__main__':
        success = reset_database()
        sys.exit(0 if success else 1)

except Exception as e:
    print(f"خطأ في استيراد الملفات: {str(e)}")
    sys.exit(1)
