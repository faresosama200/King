"""فحص الطلبات الموجودة"""
from app import create_app, db
from models import Order

app = create_app()

with app.app_context():
    orders = Order.query.all()
    print(f"\n📊 عدد الطلبات الكلي: {len(orders)}\n")
    
    print("=" * 60)
    for order in orders[:10]:
        print(f"طلب #{order.id}")
        print(f"  النوع: {order.order_type}")
        print(f"  الحالة: {order.status}")
        print(f"  العميل: {order.customer.name if order.customer else 'غير محدد'}")
        print(f"  الإجمالي: {order.total_amount} ج.م")
        print(f"  التاريخ: {order.created_at.strftime('%Y-%m-%d %H:%M')}")
        print("-" * 60)
    
    # إحصائيات حسب النوع
    print("\n📈 إحصائيات حسب نوع الطلب:")
    delivery_orders = Order.query.filter_by(order_type='delivery').all()
    dine_in_orders = Order.query.filter_by(order_type='in_house').all()
    
    print(f"  توصيل: {len(delivery_orders)}")
    print(f"  صالة: {len(dine_in_orders)}")
    
    # إحصائيات حسب الحالة
    print("\n📈 إحصائيات حسب الحالة:")
    statuses = ['pending', 'preparing', 'ready', 'delivering', 'delivered', 'cancelled']
    for status in statuses:
        count = Order.query.filter_by(status=status).count()
        if count > 0:
            print(f"  {status}: {count}")
    
    # طلبات التوصيل الجاهزة
    print("\n🚚 طلبات التوصيل (ready, delivering, delivered):")
    delivery_active = Order.query.filter(
        Order.order_type == 'delivery',
        Order.status.in_(['ready', 'delivering', 'delivered'])
    ).all()
    
    if delivery_active:
        for order in delivery_active:
            print(f"  طلب #{order.id}: {order.status} - {order.total_amount} ج.م")
    else:
        print("  ❌ لا توجد طلبات")
