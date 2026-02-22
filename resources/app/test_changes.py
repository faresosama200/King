#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
فحص شامل للتعديلات في التطبيق
"""

import os
import sys
import re
from pathlib import Path

print("\n" + "="*70)
print("🔍 فحص شامل لجميع التعديلات")
print("="*70 + "\n")

# المسارات
BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
INDEX_HTML = TEMPLATES_DIR / "index.html"
APP_JS = STATIC_DIR / "app.js"

errors_found = []
warnings = []
success_items = []

# ============================================
# 1. فحص وجود الملفات
# ============================================
print("1️⃣ فحص وجود الملفات الأساسية:\n")

files_to_check = {
    "index.html": INDEX_HTML,
    "app.js": APP_JS,
    "models.py": BASE_DIR / "models.py",
    "routes.py": BASE_DIR / "routes.py",
    "app.py": BASE_DIR / "app.py"
}

for name, path in files_to_check.items():
    if path.exists():
        size_kb = path.stat().st_size / 1024
        print(f"   ✅ {name} ({size_kb:.1f} KB)")
        success_items.append(f"ملف {name} موجود")
    else:
        error = f"ملف {name} غير موجود في {path}"
        print(f"   ❌ {error}")
        errors_found.append(error)

# ============================================
# 2. فحص وجود التعديلات في HTML
# ============================================
print("\n2️⃣ فحص التعديلات في index.html:\n")

with open(INDEX_HTML, 'r', encoding='utf-8') as f:
    html_content = f.read()

html_checks = {
    "أزرار طلبات التوصيل": "طلبات التوصيل",
    "أزرار طلبات الصالة": "طلبات الصالة",
    "showNewOrderModal دوال": "showNewOrderModal",
    "حذف Quick Stats": "<!-- Quick Stats"
}

for check_name, pattern in html_checks.items():
    if pattern in html_content:
        print(f"   ✅ {check_name}")
        success_items.append(f"في HTML: {check_name}")
    else:
        if check_name == "حذف Quick Stats":
            # هذا يجب أن يكون غير موجود
            if "<!-- Quick Stats" not in html_content and "Quick Stats" not in html_content:
                print(f"   ✅ {check_name} - تم حذفه بنجاح")
                success_items.append(f"في HTML: {check_name}")
            else:
                warning = f"لم يتم حذف {check_name} بالكامل"
                print(f"   ⚠️ {warning}")
                warnings.append(warning)
        else:
            error = f"نمط '{pattern}' غير موجود في HTML"
            print(f"   ❌ {error}")
            errors_found.append(error)

# ============================================
# 3. فحص وجود الدوال في JavaScript
# ============================================
print("\n3️⃣ فحص الدوال في app.js:\n")

with open(APP_JS, 'r', encoding='utf-8') as f:
    js_content = f.read()

# قراءة missing_functions.js أيضاً
MISSING_JS = STATIC_DIR / "missing_functions.js"
with open(MISSING_JS, 'r', encoding='utf-8') as f:
    missing_js_content = f.read()

js_functions = {
    "showNewOrderModal": "function showNewOrderModal",
    "proceedWithOrder": "function proceedWithOrder",
    "showNotification": "function showNotification",
    "loadMenuItems": "function loadMenuItems",
    "loadSizes": "function loadSizes"
}

for func_name, pattern in js_functions.items():
    # ابحث في app.js أو missing_functions.js
    if pattern in js_content or pattern in missing_js_content or f"async {pattern}" in js_content or f"async {pattern}" in missing_js_content:
        print(f"   ✅ دالة {func_name}")
        success_items.append(f"في JavaScript: دالة {func_name}")
    else:
        error = f"دالة {func_name} غير موجودة"
        print(f"   ❌ {error}")
        errors_found.append(error)

# ============================================
# 4. فحص Backend (Python)
# ============================================
print("\n4️⃣ فحص Backend Python:\n")

try:
    from app import create_app
    from models import db, MenuItem, Customer, Size, Order
    print("   ✅ جميع الاستيرادات تعمل")
    success_items.append("Backend: الاستيرادات تعمل")
    
    # إنشاء التطبيق
    try:
        app = create_app()
        print("   ✅ تطبيق Flask يتم إنشاؤه بنجاح")
        success_items.append("Backend: Flask يعمل")
        
        # فحص Routes
        api_count = len([r for r in app.url_map.iter_rules() if 'api' in str(r)])
        print(f"   ✅ عدد API Routes: {api_count}")
        success_items.append(f"Backend: {api_count} API Routes موجودة")
        
        # فحص قاعدة البيانات
        with app.app_context():
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            menu_items = db.session.query(MenuItem).count()
            customers = db.session.query(Customer).count()
            sizes = db.session.query(Size).count()
            
            print(f"   ✅ عدد جداول البيانات: {len(tables)}")
            print(f"   ✅ عدد الأصناف: {menu_items}")
            print(f"   ✅ عدد العملاء: {customers}")
            print(f"   ✅ عدد الأحجام: {sizes}")
            success_items.append(f"Database: {menu_items} أصناف، {sizes} أحجام")
            
    except Exception as e:
        error = f"خطأ في Flask: {str(e)}"
        print(f"   ❌ {error}")
        errors_found.append(error)
        
except ImportError as e:
    error = f"خطأ في الاستيرادات: {str(e)}"
    print(f"   ❌ {error}")
    errors_found.append(error)

# ============================================
# 5. فحص المزامنة والتطبيق المعبأ
# ============================================
print("\n5️⃣ فحص التطبيق المعبأ (app.asar.unpacked):\n")

packed_index = Path("i:\\قديم\\resources\\app.asar.unpacked\\templates\\index.html")
packed_app_js = Path("i:\\قديم\\resources\\app.asar.unpacked\\static\\app.js")

if packed_index.exists():
    with open(packed_index, 'r', encoding='utf-8') as f:
        packed_html = f.read()
    if "طلبات التوصيل" in packed_html:
        print("   ✅ app.asar.unpacked متحدث")
        success_items.append("Packaging: الملفات المعبأة محدثة")
    else:
        warning = "ملفات app.asar.unpacked قد تكون قديمة"
        print(f"   ⚠️ {warning}")
        warnings.append(warning)
else:
    print("   ⚠️ لم يتم العثور على app.asar.unpacked")

# ============================================
# ملخص النتائج
# ============================================
print("\n" + "="*70)
print("📊 ملخص الفحص\n")

print(f"✅ عناصر نجحت: {len(success_items)}")
for item in success_items[:5]:
    print(f"   • {item}")
if len(success_items) > 5:
    print(f"   ... و {len(success_items)-5} عناصر أخرى")

if warnings:
    print(f"\n⚠️ تحذيرات: {len(warnings)}")
    for warning in warnings:
        print(f"   • {warning}")

if errors_found:
    print(f"\n❌ أخطاء: {len(errors_found)}")
    for error in errors_found:
        print(f"   • {error}")
    sys.exit(1)
else:
    print(f"\n✅✅✅ جميع الفحوصات نجحت!")
    print("\n🎯 التطبيق جاهز للتشغيل!")

print("="*70 + "\n")
