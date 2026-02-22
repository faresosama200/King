"""إنشاء فواتير للطلبات المكتملة التي ليس لها فواتير"""
from app import create_app, db
from models import Order, Invoice
from datetime import datetime
import uuid

app = create_app()

with app.app_context():
    # البحث عن الطلبات المكتملة بدون فواتير
    completed_orders = Order.query.filter(
        Order.status == 'delivered',
        ~Order.invoice.has()  # الطلبات التي ليس لها فاتورة
    ).all()
    
    print(f"\n📊 عدد الطلبات المكتملة بدون فواتير: {len(completed_orders)}\n")
    
    if not completed_orders:
        print("✅ جميع الطلبات المكتملة لديها فواتير")
    else:
        print("🔄 جاري إنشاء الفواتير...\n")
        
        for order in completed_orders:
            invoice_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
            
            invoice = Invoice(
                invoice_number=invoice_number,
                order_id=order.id,
                total_amount=order.total_amount,
                tax_amount=order.tax,
                discount_amount=order.discount,
                issued_at=order.completed_at or datetime.now()
            )
            
            db.session.add(invoice)
            
            print(f"✅ تم إنشاء فاتورة {invoice_number} للطلب #{order.id}")
        
        db.session.commit()
        print(f"\n✅ تم إنشاء {len(completed_orders)} فاتورة بنجاح!")
