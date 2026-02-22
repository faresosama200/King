#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys
from io import TextIOWrapper

# إعداد UTF-8 للـ stdout
if sys.stdout.encoding != 'utf-8':
    sys.stdout = TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

os.chdir(os.path.dirname(__file__))
sys.path.insert(0, os.getcwd())

# حذف ملف قاعدة البيانات إذا كان موجوداً
db_file = 'restaurant.db'
if os.path.exists(db_file):
    os.remove(db_file)
    print(f"✓ تم حذف {db_file}")

# إنشاء التطبيق وقاعدة البيانات
from app import create_app, db

app = create_app()
with app.app_context():
    db.create_all()
    print("✓ تم إنشاء جميع الجداول بنجاح!")
    print("✓ قاعدة البيانات جاهزة للاستخدام")
