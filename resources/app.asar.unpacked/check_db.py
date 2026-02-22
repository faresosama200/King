from app import create_app
app = create_app()
with app.app_context():
    from models import Category, MenuItem, Size
    cats = Category.query.order_by(Category.id).all()
    print(f"\n{'='*60}")
    print(f"✅ عدد الأصناف: {len(cats)}")
    print(f"✅ عدد المنتجات: {MenuItem.query.count()}")
    print(f"✅ عدد الأحجام: {Size.query.count()}")
    print(f"{'='*60}\n")
    
    for i, cat in enumerate(cats, 1):
        items = MenuItem.query.filter_by(category_id=cat.id).count()
        print(f"{i}. {cat.name:25} → {items} منتج")
