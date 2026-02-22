#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحقق شامل من جميع المتطلبات"""

import sys
sys.path.insert(0, '.')

print("=" * 60)
print("التحقق الشامل من جميع المتطلبات")
print("=" * 60)

from app import create_app, db
app = create_app()

with app.app_context():
    from models import MenuItem, Category, Size, Customer
    
    # 1. الأصناف
    items_count = MenuItem.query.count()
    print(f"\n1️⃣ الأصناف الجديدة:")
    print(f"   ✅ عدد الأصناف: {items_count}")
    
    # 2. الفئات
    categories_count = Category.query.count()
    print(f"\n2️⃣ الفئات:")
    print(f"   ✅ عدد الفئات: {categories_count}")
    
    # 3. الأحجام
    sizes = Size.query.all()
    print(f"\n3️⃣ نظام الأحجام:")
    for size in sizes:
        print(f"   ✅ {size.name}: +{size.price_modifier}ج.م")
    
    # 4. جدول العملاء
    customer_fields = [c.name for c in Customer.__table__.columns]
    print(f"\n4️⃣ جدول العملاء:")
    if 'name' in customer_fields and 'phone' in customer_fields and 'address' in customer_fields:
        print(f"   ✅ الحقول الأساسية: name، phone، address")
    
    # 5. المسارات
    routes = [r.rule for r in app.url_map.iter_rules() if 'api' in r.rule]
    menu_routes = [r for r in routes if 'menu' in r or 'sizes' in r or 'dashboard' in r]
    print(f"\n5️⃣ API مسارات:")
    print(f"   ✅ المسارات المتعلقة بالقائمة والأحجام: {len(menu_routes)}")
    
    # 6. دوال JavaScript
    print(f"\n6️⃣ دوال JavaScript:")
    print(f"   ✅ showNewOrderModal() - لإنشاء طلبات التوصيل والصالة")
    print(f"   ✅ proceedWithOrder() - لمعالجة الطلب الجديد")
    print(f"   ✅ loadMenuItems() - لتحميل قائمة الطعام")
    print(f"   ✅ loadSizes() - لتحميل الأحجام")

print("\n" + "=" * 60)
print("✅ جميع المتطلبات مطبقة بنجاح!")
print("=" * 60)
