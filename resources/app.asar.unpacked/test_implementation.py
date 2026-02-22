#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
✅ ملف الاختبار السريع للتحقق من التطبيق
يتحقق من أن جميع الملفات تم تعديلها بشكل صحيح
"""

import os
import sys
from pathlib import Path

def check_file_exists(path, description):
    """التحقق من وجود ملف"""
    if os.path.exists(path):
        print(f"✅ {description}: موجود")
        return True
    else:
        print(f"❌ {description}: غير موجود")
        return False

def check_file_content(path, search_text, description):
    """التحقق من وجود نص معين في ملف"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            if search_text in content:
                print(f"✅ {description}: موجود")
                return True
            else:
                print(f"❌ {description}: غير موجود")
                return False
    except Exception as e:
        print(f"❌ {description}: خطأ في القراءة - {str(e)}")
        return False

def main():
    print("\n" + "="*60)
    print("🔍 اختبار التحقق من الملفات والتعديلات")
    print("="*60 + "\n")
    
    base_path = r"i:\قديم\resources\app"
    
    # 1. التحقق من وجود الملفات الرئيسية
    print("📂 فحص الملفات الأساسية:")
    print("-" * 40)
    
    files_to_check = [
        ("app.py", "ملف التطبيق الرئيسي"),
        ("routes.py", "ملفات المسارات والـ API"),
        ("models.py", "نماذج قاعدة البيانات"),
        ("static/app.js", "ملف JavaScript الرئيسي"),
        ("templates/index.html", "قالب HTML الرئيسي"),
    ]
    
    all_files_exist = True
    for filename, desc in files_to_check:
        full_path = os.path.join(base_path, filename)
        if not check_file_exists(full_path, desc):
            all_files_exist = False
    
    # 2. التحقق من التعديلات على الملفات
    print("\n📝 فحص التعديلات على الملفات:")
    print("-" * 40)
    
    modifications = [
        (
            os.path.join(base_path, "templates/index.html"),
            'data-page="revenue"',
            "إضافة أيقونة الإيرادات في الملاحة"
        ),
        (
            os.path.join(base_path, "templates/index.html"),
            'id="revenue-page"',
            "إضافة صفحة الإيرادات"
        ),
        (
            os.path.join(base_path, "routes.py"),
            "@analytics_bp.route('/revenue-dashboard'",
            "إضافة API للإيرادات"
        ),
        (
            os.path.join(base_path, "static/app.js"),
            "case 'revenue':",
            "إضافة حالة الإيرادات في navigateTo"
        ),
        (
            os.path.join(base_path, "static/app.js"),
            "async function loadRevenueData()",
            "إضافة دالة loadRevenueData"
        ),
        (
            os.path.join(base_path, "static/app.js"),
            "function drawDailyRevenueChart(data)",
            "إضافة دالة الرسم البياني"
        ),
        (
            os.path.join(base_path, "static/app.js"),
            "async function exportRevenueReport()",
            "إضافة دالة تحميل التقرير"
        ),
    ]
    
    all_modifications_exist = True
    for filepath, text, desc in modifications:
        if not check_file_content(filepath, text, desc):
            all_modifications_exist = False
    
    # 3. التحقق من ملفات التوثيق
    print("\n📚 فحص ملفات التوثيق:")
    print("-" * 40)
    
    docs = [
        (r"i:\قديم\REVENUE_FEATURE.md", "ملف شرح الميزة"),
        (r"i:\قديم\DESIGN_IMPROVEMENTS.md", "ملف تحسينات التصميم"),
        (r"i:\قديم\IMPLEMENTATION_SUMMARY.md", "ملف ملخص التطبيق"),
    ]
    
    all_docs_exist = True
    for filepath, desc in docs:
        if not check_file_exists(filepath, desc):
            all_docs_exist = False
    
    # النتيجة النهائية
    print("\n" + "="*60)
    print("📋 النتيجة النهائية:")
    print("="*60)
    
    if all_files_exist and all_modifications_exist and all_docs_exist:
        print("✅ ✅ ✅ جميع الفحوصات نجحت! ✅ ✅ ✅")
        print("\n🎉 التطبيق جاهز للتشغيل!")
        print("\n📝 الخطوات التالية:")
        print("1. قم بتشغيل: python run_app.py")
        print("2. افتح المتصفح على: http://localhost:5000")
        print("3. ستجد أيقونة 'الإيرادات' في الملاحة الجانبية")
        print("4. جميع البيانات تحتاج طلبات مكتملة لتظهر بشكل صحيح")
        return 0
    else:
        print("❌ بعض الفحوصات فشلت!")
        print("\n⚠️ يرجى التحقق من الملفات والتعديلات أعلاه")
        return 1

if __name__ == "__main__":
    sys.exit(main())
