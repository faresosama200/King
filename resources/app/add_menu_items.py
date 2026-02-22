#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
سكريبت لإضافة الأصناف الجديدة والأحجام إلى قاعدة البيانات
"""

from app import create_app
from models import Category, MenuItem, Size, db
import logging

logger = logging.getLogger(__name__)

def add_sizes():
    """إضافة أحجام المنتجات"""
    # تحقق من وجود الأحجام
    sizes_data = [
        {'name': 'صغير', 'price_modifier': 0},
        {'name': 'وسط', 'price_modifier': 2},
        {'name': 'كبير', 'price_modifier': 5},
    ]
    
    for size_data in sizes_data:
        if not Size.query.filter_by(name=size_data['name']).first():
            size = Size(
                name=size_data['name'],
                price_modifier=size_data['price_modifier']
            )
            db.session.add(size)
            print(f"✓ تم إضافة حجم: {size_data['name']}")
    
    db.session.commit()
    print("✅ تم إضافة الأحجام بنجاح\n")

def add_categories():
    """إضافة الفئات"""
    categories_data = [
        'الفطير',
        'المقبلات',
        'الحواوشي',
        'السندوتشات',
        'البيتزا',
        'الكريب',
        'المكرونات',
        'الحرش',
        'المشاوي'
    ]
    
    for cat_name in categories_data:
        if not Category.query.filter_by(name=cat_name).first():
            category = Category(name=cat_name)
            db.session.add(category)
            print(f"✓ تم إضافة فئة: {cat_name}")
    
    db.session.commit()
    print("✅ تم إضافة الفئات بنجاح\n")

def add_menu_items():
    """إضافة الأصناف الجديدة"""
    menu_items_data = [
        # الفطير
        {'name': 'الفطير الحادق', 'category': 'الفطير', 'price': 15, 'description': 'فطير حار لذيذ'},
        {'name': 'الفطير الحلو', 'category': 'الفطير', 'price': 15, 'description': 'فطير حلو شهي'},
        {'name': 'الفطير المكس', 'category': 'الفطير', 'price': 18, 'description': 'فطير مشكل'},
        
        # المقبلات
        {'name': 'مقبلات متنوعة', 'category': 'المقبلات', 'price': 25, 'description': 'مشكل من المقبلات'},
        
        # الحواوشي
        {'name': 'حواوشي عادي', 'category': 'الحواوشي', 'price': 20, 'description': 'حواوشي لذيذة'},
        {'name': 'حواوشي بالجبن', 'category': 'الحواوشي', 'price': 25, 'description': 'حواوشي مع جبن'},
        
        # السندوتشات
        {'name': 'سندوتش سوري', 'category': 'السندوتشات', 'price': 18, 'description': 'سندوتش سوري أصلي'},
        
        # البيتزا
        {'name': 'بيتزا إيطالي', 'category': 'البيتزا', 'price': 30, 'description': 'بيتزا إيطالية أصلية'},
        {'name': 'بيتزا مكس', 'category': 'البيتزا', 'price': 35, 'description': 'بيتزا مشكلة'},
        
        # الكريب
        {'name': 'كريب حلو', 'category': 'الكريب', 'price': 20, 'description': 'كريب حلو لذيذ'},
        {'name': 'كريب مكس', 'category': 'الكريب', 'price': 25, 'description': 'كريب مشكل'},
        
        # المكرونات
        {'name': 'مكرونات إيطالي', 'category': 'المكرونات', 'price': 28, 'description': 'مكرونات إيطالية'},
        {'name': 'مكرونات مكس', 'category': 'المكرونات', 'price': 32, 'description': 'مكرونات مشكلة'},
        
        # الحرش
        {'name': 'حرش', 'category': 'الحرش', 'price': 22, 'description': 'حرش شهي'},
        
        # المشاوي
        {'name': 'مشاوي', 'category': 'المشاوي', 'price': 40, 'description': 'مشاوي متنوعة'},
    ]
    
    for item_data in menu_items_data:
        # البحث عن الفئة
        category = Category.query.filter_by(name=item_data['category']).first()
        if not category:
            print(f"⚠️  تحذير: الفئة '{item_data['category']}' غير موجودة")
            continue
        
        # التحقق من عدم وجود الصنف - افحص الاسم فقط
        existing = db.session.execute(
            db.text("SELECT id FROM menu_items WHERE name = :name"),
            {'name': item_data['name']}
        ).first()
        
        if not existing:
            menu_item = MenuItem(
                name=item_data['name'],
                category_id=category.id,
                price=item_data['price'],
                description=item_data.get('description', ''),
                is_available=True
            )
            db.session.add(menu_item)
            print(f"✓ تم إضافة صنف: {item_data['name']}")
    
    db.session.commit()
    print("✅ تم إضافة الأصناف بنجاح\n")

if __name__ == '__main__':
    print("=" * 50)
    print("إضافة الأصناف والأحجام إلى قاعدة البيانات")
    print("=" * 50 + "\n")
    
    try:
        app = create_app()
        with app.app_context():
            add_sizes()
            add_categories()
            add_menu_items()
        print("✅ تمت جميع العمليات بنجاح!")
    except Exception as e:
        print(f"❌ حدث خطأ: {e}")
        logger.error(f"خطأ في إضافة البيانات: {e}")

