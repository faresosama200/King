# ===== نظام طباعة الفواتير والتقارير =====
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from io import BytesIO
from datetime import datetime
from models import Order, Invoice

class InvoicePrinter:
    """
    فئة لطباعة الفواتير بصيغة PDF
    تقوم بتحويل بيانات الطلب إلى فاتورة احترافية
    """
    
    @staticmethod
    def generate_pdf(order_id):
        """
        توليد ملف PDF للفاتورة
        الصيغة: الإجمالي = (المجموع - الضريبة + الخصم)
        """
        order = Order.query.get(order_id)
        if not order:
            return None
        
        invoice = order.invoice
        if not invoice:
            return None
        
        # إنشاء ملف PDF في الذاكرة (BytesIO)
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        
        # تعريف الأنماط
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=1
        )
        
        # نمط رأس الفاتورة
        header_style = ParagraphStyle(
            'Header',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            alignment=1
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6
        )
        
        # قائمة العناصر التي ستُضاف إلى PDF - نسختين
        elements = []
        
        # دالة مساعدة لبناء محتوى الفاتورة
        def build_invoice_content():
            invoice_elements = []
            
            # اسم المطعم في الرأس مع تزيين
            restaurant_header = """
            <b style="font-size: 18px;">🍽️ مطعم المغربي 🍽️</b><br/>
            <i style="font-size: 10px;">المطعم الأصلي للمأكولات المغربية الفاخرة</i><br/>
            <i style="font-size: 9px;">📞 01500333447 | 🏪 القاهرة، مصر</i>
            """
            invoice_elements.append(Paragraph(restaurant_header, header_style))
            invoice_elements.append(Spacer(1, 0.3*cm))
            
            # فاصل
            invoice_elements.append(Paragraph("=" * 80, normal_style))
            invoice_elements.append(Spacer(1, 0.2*cm))
            
            # العنوان الرئيسي
            title = Paragraph("<b>📄 الفاتورة / الإيصال</b>", title_style)
            invoice_elements.append(title)
            invoice_elements.append(Spacer(1, 0.3*cm))
            
            # نوع الطلب
            order_type_ar = "داخلي (الصالة)" if order.order_type == "dine_in" else "توصيل" if order.order_type == "delivery" else "استلام"
            
            # معلومات الفاتورة الأساسية
            invoice_info = f"""
            <b>رقم الفاتورة:</b> {invoice.invoice_number}<br/>
            <b>رقم الطلب:</b> {order.order_number}<br/>
            <b>نوع الطلب:</b> {order_type_ar}<br/>
            <b>التاريخ والوقت:</b> {invoice.issued_at.strftime('%Y-%m-%d %H:%M:%S')}<br/>
            """
            
            if order.customer:
                invoice_info += f"<b>العميل:</b> {order.customer.name}<br/>"
            
            invoice_elements.append(Paragraph(invoice_info, normal_style))
            invoice_elements.append(Spacer(1, 0.5*cm))
            
            # جدول العناصر المطلوبة
            table_data = [
                ['الصنف', 'الكمية', 'السعر للوحدة', 'الإجمالي']
            ]
            
            for item in order.items:
                table_data.append([
                    item.menu_item.name,
                    str(item.quantity),
                    f"{item.unit_price:.2f} ج.م",
                    f"{item.total_price:.2f} ج.م"
                ])
            
            # إضافة صفوف الملخص المالي
            table_data.append(['', '', '', ''])  # صف فارغ
            table_data.append(['', '', '<b>الإجمالي الفرعي:</b>', f"<b>{invoice.subtotal:.2f} ج.م</b>"])
            
            # إضافة الضريبة إذا كانت موجودة
            if invoice.tax_amount > 0:
                table_data.append(['', '', '<b>الضريبة (15%):</b>', f"<b>{invoice.tax_amount:.2f} ج.م</b>"])
            
            # إضافة الخصم إذا كان موجوداً
            if invoice.discount_amount > 0:
                table_data.append(['', '', '<b>الخصم:</b>', f"<b>-{invoice.discount_amount:.2f} ج.م</b>"])
            
            # إضافة رسوم التوصيل إذا كانت موجودة
            if order.delivery_fee and order.delivery_fee > 0:
                table_data.append(['', '', '<b>رسوم التوصيل:</b>', f"<b>{order.delivery_fee:.2f} ج.م</b>"])
            
            # المجموع النهائي
            final_total = invoice.total_amount + (order.delivery_fee if order.delivery_fee else 0)
            table_data.append(['', '', '<b style="font-size: 12px;">المجموع النهائي:</b>', 
                             f"<b style=\"font-size: 12px;\">{final_total:.2f} ج.م</b>"])
            
            # إنشاء الجدول بتنسيق احترافي
            table = Table(table_data, colWidths=[5.5*cm, 2*cm, 3*cm, 3*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -5), [colors.white, colors.HexColor('#f9f9f9')]),
                ('BACKGROUND', (0, -4), (-1, -1), colors.HexColor('#f0f0f0')),
            ]))
            
            invoice_elements.append(table)
            invoice_elements.append(Spacer(1, 0.5*cm))
            
            # معلومات التوصيل إذا كانت موجودة
            if order.order_type == "delivery" and order.delivery_address:
                delivery_info = f"""
                <b>📍 بيانات التوصيل:</b><br/>
                العنوان: {order.delivery_address}<br/>
                رقم الهاتف: {order.delivery_phone if order.delivery_phone else 'غير محدد'}<br/>
                """
                invoice_elements.append(Paragraph(delivery_info, normal_style))
                invoice_elements.append(Spacer(1, 0.3*cm))
            
            # فاصل
            invoice_elements.append(Paragraph("=" * 80, normal_style))
            
            # رسالة الشكر الرئيسية
            thank_you = Paragraph("<b><i>🙏 شكراً لك على تعاملك معنا! 🙏</i></b>", header_style)
            invoice_elements.append(Spacer(1, 0.3*cm))
            invoice_elements.append(thank_you)
            
            # معلومات الاتصال
            contact_info = f"""
            <br/>
            📞 للتواصل: 01500333447<br/>
            🏪 مطعم المغربي - القاهرة<br/>
            ⭐ نتمنى لك وجبة شهية! 🍽️
            """
            invoice_elements.append(Paragraph(contact_info, normal_style))
            
            return invoice_elements
        
        # إضافة النسخة الأولى
        elements.extend(build_invoice_content())
        elements.append(Spacer(1, 1*cm))
        elements.append(Paragraph("="*80, normal_style))
        elements.append(Spacer(1, 1*cm))
        
        # إضافة النسخة الثانية
        elements.extend(build_invoice_content())
        
        # بناء وإرجاع PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_receipt_kitchen(order_id):
        """
        توليد رسيت للمطبخ (بدون تفاصيل مالية - فقط الأصناف)
        """
        order = Order.query.get(order_id)
        if not order:
            return None
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#d32f2f'),
            spaceAfter=15,
            alignment=1,
            fontName='Helvetica-Bold'
        )
        
        header_style = ParagraphStyle(
            'Header',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#333333'),
            spaceAfter=8,
            alignment=1
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=4
        )
        
        elements = []
        
        # العنوان
        elements.append(Paragraph("🍳 رسيت المطبخ", title_style))
        elements.append(Spacer(1, 0.2*cm))
        
        # البيانات الأساسية
        receipt_info = f"""
        <b>رقم الطلب:</b> {order.order_number}<br/>
        <b>النوع:</b> {'صالة' if order.order_type == 'dine_in' else 'توصيل' if order.order_type == 'delivery' else 'استلام'}<br/>
        <b>الوقت:</b> {order.created_at.strftime('%H:%M:%S')}<br/>
        <b>الطاولة:</b> {order.table.table_number if order.table else '-'}<br/>
        """
        
        if order.notes:
            receipt_info += f"<b>ملاحظات:</b> {order.notes}<br/>"
        
        elements.append(Paragraph(receipt_info, normal_style))
        elements.append(Spacer(1, 0.3*cm))
        
        # جدول الأصناف فقط
        table_data = [['الصنف', 'الكمية']]
        for item in order.items:
            table_data.append([
                item.menu_item.name,
                str(item.quantity)
            ])
        
        table = Table(table_data, colWidths=[10*cm, 3*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#d32f2f')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 2, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.5*cm))
        
        # رسالة الإعداد
        elements.append(Paragraph("<b>يرجى الانتهاء في أقرب وقت ⏱️</b>", header_style))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer

    @staticmethod
    def generate_receipt_customer(order_id):
        """
        توليد رسيت للعميل (مع التفاصيل المالية والعنوان والوقت)
        """
        order = Order.query.get(order_id)
        if not order:
            return None
        
        invoice = order.invoice
        if not invoice:
            return None
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#10b981'),
            spaceAfter=15,
            alignment=1,
            fontName='Helvetica-Bold'
        )
        
        header_style = ParagraphStyle(
            'Header',
            parent=styles['Heading2'],
            fontSize=11,
            textColor=colors.HexColor('#333333'),
            spaceAfter=6,
            alignment=1
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=4
        )
        
        elements = []
        
        # رأس المطعم
        elements.append(Paragraph("🍽️ <b>مطعم المغربي</b>", header_style))
        elements.append(Spacer(1, 0.1*cm))
        
        # العنوان الرئيسي
        elements.append(Paragraph("📄 إيصال العميل", title_style))
        elements.append(Spacer(1, 0.2*cm))
        
        # البيانات الأساسية
        order_type_ar = "صالة" if order.order_type == "dine_in" else "توصيل" if order.order_type == "delivery" else "استلام"
        receipt_info = f"""
        <b>رقم الإيصال:</b> {invoice.invoice_number}<br/>
        <b>رقم الطلب:</b> {order.order_number}<br/>
        <b>النوع:</b> {order_type_ar}<br/>
        <b>التاريخ والوقت:</b> {invoice.issued_at.strftime('%Y-%m-%d %H:%M:%S')}<br/>
        """
        
        # إضافة تفاصيل التوصيل إن وجدت
        if order.order_type == 'delivery':
            receipt_info += f"""
            <b>عنوان التوصيل:</b> {order.delivery_address or '-'}<br/>
            <b>رقم الجوال:</b> {order.delivery_phone or '-'}<br/>
            <b>رسم التوصيل:</b> {order.delivery_fee:.2f} ج.م<br/>
            """
        
        elements.append(Paragraph(receipt_info, normal_style))
        elements.append(Spacer(1, 0.3*cm))
        
        # جدول الأصناف مع الأسعار
        table_data = [['الصنف', 'الكمية', 'السعر', 'الإجمالي']]
        for item in order.items:
            table_data.append([
                item.menu_item.name,
                str(item.quantity),
                f"{item.unit_price:.2f}",
                f"{item.total_price:.2f}"
            ])
        
        # الملخص المالي
        table_data.append(['', '', 'الإجمالي:', f"{invoice.subtotal:.2f} ج.م"])
        table_data.append(['', '', 'الضريبة (15%):', f"{invoice.tax_amount:.2f} ج.م"])
        
        if order.delivery_fee > 0:
            table_data.append(['', '', 'التوصيل:', f"{order.delivery_fee:.2f} ج.م"])
        
        if invoice.discount_amount > 0:
            table_data.append(['', '', 'الخصم:', f"-{invoice.discount_amount:.2f} ج.م"])
        
        table_data.append(['', '', '<b>المجموع:</b>', f"<b>{invoice.total_amount:.2f} ج.م</b>"])
        
        table = Table(table_data, colWidths=[5*cm, 2*cm, 2.5*cm, 2.5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f9f7')]),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.4*cm))
        
        # معاد الاستلام والملاحظات
        if order.prepared_at:
            elements.append(Paragraph(f"<b>وقت الاستعداد:</b> {order.prepared_at.strftime('%H:%M:%S')}", normal_style))
        if order.collected_at:
            elements.append(Paragraph(f"<b>وقت الاستلام:</b> {order.collected_at.strftime('%H:%M:%S')}", normal_style))
        
        elements.append(Spacer(1, 0.3*cm))
        
        # رسالة الشكر
        elements.append(Paragraph("<b>شكراً لتفضلك بالتعامل معنا! 🙏</b>", header_style))
        elements.append(Spacer(1, 0.1*cm))
        elements.append(Paragraph("📞 01500333447 | 🏪 القاهرة", normal_style))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer
        """
        توليد تقرير يومي شامل بصيغة PDF يشمل:
        - الإيرادات والطلبات
        - المخزون والمكونات
        - الخامات المستخدمة واللازم
        """
        from models import MenuItem, InventoryItem, InventoryLog
        from sqlalchemy import func
        
        if not date:
            from datetime import date as date_class
            date = date_class.today()
        
        # إنشاء ملف PDF في الذاكرة
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=20,
            alignment=1,
            fontName='Helvetica-Bold'
        )
        
        section_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#646e9c'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Helvetica-Bold'
        )
        
        normal_style = styles['Normal']
        
        elements = []
        
        # العنوان الرئيسي
        title = Paragraph(f"📊 <b>التقرير اليومي الشامل</b><br/>{date.strftime('%d/%m/%Y')}", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3*cm))
        
        # ===== القسم الأول: الإيرادات والطلبات =====
        elements.append(Paragraph("📈 الإيرادات والطلبات", section_style))
        
        from datetime import datetime as dt
        start_of_day = dt.combine(date, dt.min.time())
        end_of_day = dt.combine(date, dt.max.time())
        
        orders_today = Order.query.filter(
            Order.created_at.between(start_of_day, end_of_day)
        ).all()
        
        total_revenue = sum(o.total_amount for o in orders_today)
        completed_orders = len([o for o in orders_today if o.status == 'completed'])
        pending_orders = len([o for o in orders_today if o.status == 'pending'])
        
        revenue_data = [
            ['العنصر', 'القيمة'],
            ['عدد الطلبات', str(len(orders_today))],
            ['الطلبات المنجزة', str(completed_orders)],
            ['الطلبات المعلقة', str(pending_orders)],
            ['إجمالي الإيرادات', f'{total_revenue:.2f} ج.م'],
            ['متوسط الطلب', f'{(total_revenue/len(orders_today) if orders_today else 0):.2f} ج.م']
        ]
        
        revenue_table = Table(revenue_data, colWidths=[7*cm, 7*cm])
        revenue_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#646e9c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f5f5f5')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
        ]))
        elements.append(revenue_table)
        elements.append(Spacer(1, 0.5*cm))
        
        # ===== القسم الثاني: المخزون الحالي =====
        elements.append(Paragraph("📦 حالة المخزون", section_style))
        
        inventory_items = InventoryItem.query.all()
        inventory_data = [['اسم الصنف', 'الكمية الحالية', 'الحد الأدنى', 'الحالة']]
        
        for item in inventory_items:
            status = '⚠️ منخفض' if item.quantity <= item.minimum_level else '✅ آمن'
            inventory_data.append([
                item.name,
                f'{item.quantity:.1f} {item.unit}',
                f'{item.minimum_level:.1f} {item.unit}',
                status
            ])
        
        if len(inventory_data) > 1:
            inventory_table = Table(inventory_data, colWidths=[5*cm, 4*cm, 4*cm, 3*cm])
            inventory_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#646e9c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
            ]))
            elements.append(inventory_table)
        elements.append(Spacer(1, 0.5*cm))
        
        # ===== القسم الثالث: الخامات المستخدمة =====
        elements.append(Paragraph("🔧 الخامات المستخدمة اليوم", section_style))
        
        inventory_logs = InventoryLog.query.filter(
            InventoryLog.created_at.between(start_of_day, end_of_day)
        ).all()
        
        used_items = {}
        for log in inventory_logs:
            if log.type == 'usage':
                if log.item_id not in used_items:
                    used_items[log.item_id] = {
                        'name': log.inventory_item.name,
                        'quantity': 0,
                        'unit': log.inventory_item.unit
                    }
                used_items[log.item_id]['quantity'] += log.quantity
        
        usage_data = [['الخامة', 'الكمية المستخدمة']]
        for item_id, info in used_items.items():
            usage_data.append([
                info['name'],
                f'{info["quantity"]:.1f} {info["unit"]}'
            ])
        
        if len(usage_data) > 1:
            usage_table = Table(usage_data, colWidths=[10*cm, 4*cm])
            usage_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#646e9c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
            ]))
            elements.append(usage_table)
        else:
            elements.append(Paragraph("لا توجد خامات مستخدمة اليوم", normal_style))
        
        elements.append(Spacer(1, 0.5*cm))
        
        # ===== القسم الرابع: الأصناف الناقصة =====
        elements.append(Paragraph("⚠️ الأصناف الناقصة (اللازم طلبها)", section_style))
        
        low_stock = InventoryItem.query.filter(
            InventoryItem.quantity <= InventoryItem.minimum_level
        ).all()
        
        low_data = [['الصنف', 'الكمية الحالية', 'الكمية المطلوبة']]
        for item in low_stock:
            needed = item.minimum_level * 2 - item.quantity
            low_data.append([
                item.name,
                f'{item.quantity:.1f} {item.unit}',
                f'{needed:.1f} {item.unit}'
            ])
        
        if len(low_data) > 1:
            low_table = Table(low_data, colWidths=[6*cm, 4*cm, 4*cm])
            low_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#d9534f')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#fff5f5'), colors.HexColor('#ffe5e5')])
            ]))
            elements.append(low_table)
        else:
            elements.append(Paragraph("✅ جميع الأصناف بكميات كافية", normal_style))
        
        elements.append(Spacer(1, 1*cm))
        
        # التوقيع والتاريخ
        footer = f"""
        <br/><br/>
        <b>تقرير تم إنشاؤه من نظام إدارة مطعم المغربي</b><br/>
        التاريخ والوقت: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}<br/>
        📞 للتواصل: 01500333447
        """
        elements.append(Paragraph(footer, normal_style))
        
        # بناء وإرجاع PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer
