#!/usr/bin/env python
# -*- coding: utf-8 -*-

# ===== اختبار نظام طباعة الفواتير للصيانة والتشخيص =====

import unittest
from datetime import datetime
from app import app, db
from models import Order, OrderItem, MenuItem, Category, Customer
import json

class ReceiptPrinterTestCase(unittest.TestCase):
    """مجموعة اختبارات نظام طباعة الفواتير"""
    
    def setUp(self):
        """إعداد بيئة الاختبار"""
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            self._create_test_data()
    
    def tearDown(self):
        """تنظيف بعد الاختبار"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def _create_test_data(self):
        """إنشاء بيانات اختبار"""
        # إنشاء فئة
        category = Category(name='الفطور', icon='🥐')
        db.session.add(category)
        db.session.flush()
        
        # إنشاء صنف
        menu_item = MenuItem(
            name='ساندويتش كباب',
            price=45.0,
            category_id=category.id
        )
        db.session.add(menu_item)
        db.session.flush()
        
        # إنشاء عميل
        customer = Customer(
            name='أحمد محمود',
            phone='+966501234567'
        )
        db.session.add(customer)
        db.session.flush()
        
        # إنشاء طلب
        order = Order(
            order_number='TEST-001',
            customer_id=customer.id,
            order_type='dine_in',
            status='pending',
            total_amount=45.0,
            tax=6.75,
            discount=0
        )
        db.session.add(order)
        db.session.flush()
        
        # إضافة عنصر للطلب
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            quantity=1,
            unit_price=45.0
        )
        db.session.add(order_item)
        
        db.session.commit()
        
        self.test_order_id = order.id
        self.test_order_number = order.order_number
    
    # ===== اختبارات API =====
    
    def test_get_receipt(self):
        """اختبار الحصول على الفاتورة"""
        response = self.client.get(f'/api/orders/{self.test_order_id}/receipt')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('receipt_html', data['data'])
        self.assertIn('order_number', data['data'])
    
    def test_print_receipt(self):
        """اختبار طباعة الفاتورة"""
        response = self.client.post(
            f'/api/orders/{self.test_order_id}/print-receipt'
        )
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['order_number'], self.test_order_number)
    
    def test_auto_print_on_pending(self):
        """اختبار الطباعة التلقائية على pending"""
        response = self.client.post(
            f'/api/orders/{self.test_order_id}/auto-print'
        )
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
    
    def test_print_all_pending(self):
        """اختبار طباعة جميع الطلبات المعلقة"""
        response = self.client.post('/api/orders/print-all-pending')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertGreater(data['data']['printed'], 0)
    
    def test_invalid_order(self):
        """اختبار الحصول على فاتورة لطلب غير موجود"""
        response = self.client.get('/api/orders/99999/receipt')
        self.assertEqual(response.status_code, 404)
        
        data = json.loads(response.data)
        self.assertFalse(data['success'])
    
    # ===== اختبارات قاعدة البيانات =====
    
    def test_receipt_printed_flag(self):
        """اختبار علم الطباعة"""
        with self.app.app_context():
            from receipt_printer import print_receipt_for_order
            
            # قبل الطباعة
            order = Order.query.get(self.test_order_id)
            self.assertFalse(order.receipt_printed)
            
            # بعد الطباعة
            result = print_receipt_for_order(self.test_order_id)
            self.assertTrue(result['success'])
            
            order = Order.query.get(self.test_order_id)
            self.assertTrue(order.receipt_printed)
            self.assertIsNotNone(order.receipt_printed_at)
    
    def test_auto_print_enabled(self):
        """اختبار تفعيل الطباعة التلقائية"""
        with self.app.app_context():
            order = Order.query.get(self.test_order_id)
            self.assertTrue(order.auto_print_enabled)
            
            # تعطيل الطباعة التلقائية
            order.auto_print_enabled = False
            db.session.commit()
            
            order = Order.query.get(self.test_order_id)
            self.assertFalse(order.auto_print_enabled)
    
    # ===== اختبارات المحتوى =====
    
    def test_receipt_contains_order_number(self):
        """اختبار احتواء الفاتورة على رقم الطلب"""
        with self.app.app_context():
            from receipt_printer import receipt_printer
            
            order = Order.query.get(self.test_order_id)
            receipt_html = receipt_printer.generate_receipt_html(order)
            
            self.assertIn(self.test_order_number, receipt_html)
    
    def test_receipt_contains_total_amount(self):
        """اختبار احتواء الفاتورة على المبلغ الإجمالي"""
        with self.app.app_context():
            from receipt_printer import receipt_printer
            
            order = Order.query.get(self.test_order_id)
            receipt_html = receipt_printer.generate_receipt_html(order)
            
            self.assertIn('45', receipt_html)  # السعر
    
    def test_receipt_contains_restaurant_name(self):
        """اختبار احتواء الفاتورة على اسم المطعم"""
        with self.app.app_context():
            from receipt_printer import receipt_printer, RECEIPT_CONFIG
            
            order = Order.query.get(self.test_order_id)
            receipt_html = receipt_printer.generate_receipt_html(order)
            
            self.assertIn(RECEIPT_CONFIG['restaurant_name'], receipt_html)
    
    def test_receipt_closing_message(self):
        """اختبار وجود الرسالة النهائية"""
        with self.app.app_context():
            from receipt_printer import receipt_printer, RECEIPT_MESSAGES
            
            order = Order.query.get(self.test_order_id)
            receipt_html = receipt_printer.generate_receipt_html(order)
            
            self.assertIn(RECEIPT_MESSAGES['closing'], receipt_html)
    
    # ===== اختبارات الأداء =====
    
    def test_receipt_generation_time(self):
        """اختبار سرعة توليد الفاتورة"""
        import time
        
        with self.app.app_context():
            from receipt_printer import receipt_printer
            
            order = Order.query.get(self.test_order_id)
            
            start_time = time.time()
            receipt_html = receipt_printer.generate_receipt_html(order)
            end_time = time.time()
            
            generation_time = end_time - start_time
            
            # يجب أن تكون الفاتورة أسرع من 1 ثانية
            self.assertLess(generation_time, 1.0)
            
            print(f"\n⏱️  وقت توليد الفاتورة: {generation_time:.4f} ثانية")
    
    def test_multiple_receipts(self):
        """اختبار طباعة عدة فواتير"""
        with self.app.app_context():
            # إنشاء عدة طلبات
            for i in range(5):
                customer = Customer(
                    name=f'عميل {i}',
                    phone=f'+966501234{i}'
                )
                db.session.add(customer)
                db.session.flush()
                
                order = Order(
                    order_number=f'TEST-{i:03d}',
                    customer_id=customer.id,
                    order_type='dine_in',
                    status='pending',
                    total_amount=45.0 * (i + 1),
                    tax=6.75,
                    discount=0
                )
                db.session.add(order)
            
            db.session.commit()
            
            # اختبار الطباعة
            response = self.client.post('/api/orders/print-all-pending')
            self.assertEqual(response.status_code, 200)
            
            data = json.loads(response.data)
            self.assertTrue(data['success'])
            print(f"\n✓ تم اختبار {data['data']['total']} فاتورات")

# ===== دوال مساعدة =====

def run_health_check():
    """فحص صحة النظام"""
    print("\n" + "="*50)
    print("🏥 فحص صحة نظام الطباعة")
    print("="*50)
    
    checks = {
        '✓ receipt_printer.py': False,
        '✓ receipt_printer.js': False,
        '✓ API endpoints': False,
        '✓ Database fields': False,
        '✓ Frontend integration': False,
    }
    
    try:
        from receipt_printer import ReceiptPrinter
        checks['✓ receipt_printer.py'] = True
    except ImportError:
        print("❌ لم يتم العثور على receipt_printer.py")
    
    # فحص إضافي
    import os
    if os.path.exists('static/receipt_printer.js'):
        checks['✓ receipt_printer.js'] = True
    
    # طباعة النتائج
    for check, status in checks.items():
        symbol = "✅" if status else "❌"
        print(f"{symbol} {check}")
    
    print("="*50 + "\n")

# ===== تشغيل الاختبارات =====

if __name__ == '__main__':
    import sys
    
    # فحص صحة النظام أولاً
    run_health_check()
    
    # تشغيل الاختبارات
    unittest.main(
        verbosity=2,
        exit=True
    )
