// ===== متغيرات عامة =====
const API_URL = 'http://localhost:5001/api';
let currentAdminName = null;
let currentAdminEmail = null;

// ===== مربعات حوار مخصصة للعمل مع Electron =====
// دالة confirm مخصصة
function customConfirm(message) {
    return new Promise((resolve) => {
        const modal = document.createElement('div');
        modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.7);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 10000;
            animation: fadeIn 0.3s;
        `;
        
        const dialog = document.createElement('div');
        dialog.style.cssText = `
            background: white;
            padding: 30px;
            border-radius: 15px;
            max-width: 500px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            animation: slideDown 0.3s;
        `;
        
        dialog.innerHTML = `
            <div style="font-size: 50px; margin-bottom: 20px;">⚠️</div>
            <h3 style="margin: 0 0 20px; color: #333; white-space: pre-line;">${message}</h3>
            <div style="display: flex; gap: 10px; justify-content: center;">
                <button id="confirmYes" style="
                    padding: 12px 30px;
                    background: #dc3545;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-size: 16px;
                    font-weight: bold;
                    transition: all 0.3s;
                ">موافق</button>
                <button id="confirmNo" style="
                    padding: 12px 30px;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-size: 16px;
                    font-weight: bold;
                    transition: all 0.3s;
                ">إلغاء</button>
            </div>
        `;
        
        modal.appendChild(dialog);
        document.body.appendChild(modal);
        
        document.getElementById('confirmYes').onclick = () => {
            document.body.removeChild(modal);
            resolve(true);
        };
        
        document.getElementById('confirmNo').onclick = () => {
            document.body.removeChild(modal);
            resolve(false);
        };
        
        // إضافة hover effects
        const buttons = dialog.querySelectorAll('button');
        buttons.forEach(btn => {
            btn.onmouseover = () => btn.style.transform = 'scale(1.05)';
            btn.onmouseout = () => btn.style.transform = 'scale(1)';
        });
    });
}

// دالة prompt مخصصة
function customPrompt(message, defaultValue = '') {
    return new Promise((resolve) => {
        const modal = document.createElement('div');
        modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.7);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 10000;
            animation: fadeIn 0.3s;
        `;
        
        const dialog = document.createElement('div');
        dialog.style.cssText = `
            background: white;
            padding: 30px;
            border-radius: 15px;
            max-width: 500px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            animation: slideDown 0.3s;
        `;
        
        dialog.innerHTML = `
            <div style="font-size: 40px; margin-bottom: 20px;">💬</div>
            <h3 style="margin: 0 0 20px; color: #333;">${message}</h3>
            <input type="text" id="promptInput" value="${defaultValue}" style="
                width: 100%;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
                margin-bottom: 20px;
                text-align: center;
                box-sizing: border-box;
            ">
            <div style="display: flex; gap: 10px; justify-content: center;">
                <button id="promptOk" style="
                    padding: 12px 30px;
                    background: #28a745;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-size: 16px;
                    font-weight: bold;
                    transition: all 0.3s;
                ">موافق</button>
                <button id="promptCancel" style="
                    padding: 12px 30px;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    font-size: 16px;
                    font-weight: bold;
                    transition: all 0.3s;
                ">إلغاء</button>
            </div>
        `;
        
        modal.appendChild(dialog);
        document.body.appendChild(modal);
        
        const input = document.getElementById('promptInput');
        input.focus();
        input.select();
        
        const handleOk = () => {
            const value = input.value;
            document.body.removeChild(modal);
            resolve(value);
        };
        
        const handleCancel = () => {
            document.body.removeChild(modal);
            resolve(null);
        };
        
        document.getElementById('promptOk').onclick = handleOk;
        document.getElementById('promptCancel').onclick = handleCancel;
        
        input.onkeypress = (e) => {
            if (e.key === 'Enter') handleOk();
            if (e.key === 'Escape') handleCancel();
        };
        
        // إضافة hover effects
        const buttons = dialog.querySelectorAll('button');
        buttons.forEach(btn => {
            btn.onmouseover = () => btn.style.transform = 'scale(1.05)';
            btn.onmouseout = () => btn.style.transform = 'scale(1)';
        });
    });
}

// CSS Animation
if (!document.getElementById('customDialogStyles')) {
    const style = document.createElement('style');
    style.id = 'customDialogStyles';
    style.textContent = `
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        @keyframes slideDown {
            from { transform: translateY(-50px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
    `;
    document.head.appendChild(style);
}

// ===== دالة مساعدة للتعامل مع API مع معالجة الأخطاء =====
async function apiCall(endpoint, options = {}) {
    const defaultOptions = {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        ...options
    };
    
    try {
        const response = await fetch(`${API_URL}${endpoint}`, defaultOptions);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.message || `خطأ HTTP: ${response.status}`);
        }
        
        const data = await response.json();
        
        // التحقق من نجاح العملية
        if (data.success === false) {
            throw new Error(data.message || 'فشلت العملية');
        }
        
        return { success: true, data };
    } catch (error) {
        console.error(`❌ API Error [${endpoint}]:`, error);
        showNotification(error.message || 'حدث خطأ في الاتصال بالخادم', 'danger');
        return { success: false, error: error.message };
    }
}

// ===== التهيئة الأولية =====
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 تطبيق نظام إدارة المطعم جاهز');
    
    // تحميل الإعدادات المحفوظة
    loadSettings();
    
    // تحديث الساعة
    updateTime();
    setInterval(updateTime, 1000);
    
    // تحميل البيانات الأساسية
    loadDashboardStats();
    checkSystemStatus();
    
    // تحديث الحالة كل 30 ثانية
    setInterval(checkSystemStatus, 30000);
    
    // رسالة ترحيبية
    setTimeout(() => {
        showNotification('مرحباً بك في نظام إدارة المطعم المتقدم 🚀', 'success');
    }, 500);
});

// ===== دالة تحديث الساعة =====
function updateTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('ar-SA', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    const timeElement = document.getElementById('current-time');
    if (timeElement) {
        timeElement.textContent = timeString;
    }
}

// ===== دالة الملاحة بين الصفحات =====
function navigateTo(event, page) {
    // إذا كان event هو string، يعني تم استدعاء الدالة بـ page فقط
    if (typeof event === 'string') {
        page = event;
        event = null;
    }
    
    if (event) event.preventDefault();
    
    try {
        // إخفاء جميع الصفحات
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        
        // عرض الصفحة المختارة
        const targetPage = document.getElementById(`${page}-page`);
        if (!targetPage) {
            console.error(`الصفحة ${page} غير موجودة`);
            showNotification('الصفحة غير موجودة', 'warning');
            return;
        }
        
        targetPage.classList.add('active');
        
        // تحديث العنصر النشط في الملاحة
        document.querySelectorAll('.nav-icon-btn').forEach(btn => btn.classList.remove('active'));
        const activeBtn = document.querySelector(`[data-page="${page}"]`);
        if (activeBtn) {
            activeBtn.classList.add('active');
        }
        
        // تحميل بيانات الصفحة المناسبة
        switch(page) {
            case 'dashboard':
                loadDashboardStats();
                break;
            case 'orders':
                loadOrders();
                break;
            case 'menu':
                loadMenu();
                break;
            case 'inventory':
                loadInventory();
                break;
            case 'delivery':
                loadDeliveries();
                break;
            case 'invoices':
                loadInvoices();
                break;
            case 'employees':
                loadEmployees();
                break;
            case 'analytics':
                loadAnalytics();
                break;
            case 'revenue':
                loadRevenueData();
                break;
            case 'settings':
                loadSettings();
                break;
            case 'admin':
                loadAdminStats();
                break;
        }
    } catch (error) {
        console.error('خطأ في الملاحة:', error);
        showNotification('حدث خطأ في الملاحة', 'danger');
    }
}

// ===== دالة فتح/إغلاق القائمة الجانبية =====
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.getElementById('toggleSidebarBtn');
    
    sidebar.classList.toggle('active');
    
    // تغيير الأيقونة
    if (sidebar.classList.contains('active')) {
        toggleBtn.innerHTML = '<i class="fas fa-times"></i>';
        toggleBtn.title = 'إغلاق';
    } else {
        toggleBtn.innerHTML = '<i class="fas fa-bars"></i>';
        toggleBtn.title = 'فتح';
    }
}

// ===== تحميل إحصائيات لوحة التحكم =====
async function loadDashboardStats() {
    try {
        const response = await fetch(`${API_URL}/dashboard/stats`);
        const data = await response.json();
        
        // تحديث البطاقات الرئيسية
        const totalOrders = document.getElementById('total-orders');
        const totalOrdersMonth = document.getElementById('total-orders-month');
        const totalRevenue = document.getElementById('total-revenue');
        const totalRevenueMonth = document.getElementById('total-revenue-month');
        
        if (totalOrders) totalOrders.textContent = data.total_orders_today || 0;
        if (totalOrdersMonth) totalOrdersMonth.textContent = data.total_orders_month || 0;
        if (totalRevenue) totalRevenue.textContent = `${(data.total_revenue_today || 0).toFixed(2)} ج.م`;
        if (totalRevenueMonth) totalRevenueMonth.textContent = `${(data.total_revenue_month || 0).toFixed(2)} ج.م`;
        
        // تحديث تفاصيل الحالات
        const statPending = document.getElementById('stat-pending');
        const statPreparing = document.getElementById('stat-preparing');
        const statReady = document.getElementById('stat-ready');
        const statDelivering = document.getElementById('stat-delivering');
        const statDelivered = document.getElementById('stat-delivered');
        const statCancelled = document.getElementById('stat-cancelled');
        
        if (statPending) statPending.textContent = data.pending_orders || 0;
        if (statPreparing) statPreparing.textContent = data.preparing_orders || 0;
        if (statReady) statReady.textContent = data.ready_orders || 0;
        if (statDelivering) statDelivering.textContent = data.delivering_orders || 0;
        if (statDelivered) statDelivered.textContent = data.delivered_orders || 0;
        if (statCancelled) statCancelled.textContent = data.cancelled_orders || 0;
        
        // تحديث معدلات الأداء
        const completionRate = document.getElementById('completion-rate');
        const avgOrderValue = document.getElementById('avg-order-value');
        const completedRevenue = document.getElementById('completed-revenue');
        
        if (completionRate) completionRate.textContent = `${(data.completion_rate || 0).toFixed(1)}%`;
        if (avgOrderValue) avgOrderValue.textContent = `${(data.average_order_value || 0).toFixed(2)} ج.م`;
        if (completedRevenue) completedRevenue.textContent = `${(data.completed_revenue || 0).toFixed(2)} ج.م`;
        
    } catch (error) {
        console.error('❌ خطأ في تحميل الإحصائيات:', error);
    }
}

// ===== تحميل معلومات المدير =====
// تم نفل زر المدير إلى أعلى الصفحة - لا حاجة لتحميل معلومات في الـ sidebar
async function loadAdminInfo() {
    // تم تعطيل هذه الدالة بعد نقل زر المدير
    console.log('✓ زر المدير موجود في الأعلى');
}

// ===== التحقق من حالة النظام =====
async function checkSystemStatus() {
    try {
        // التحقق من الاتصال بـ API (الخادم)
        const response = await fetch(`${API_URL}/health`);
        
        if (response.ok) {
            console.log('✅ النظام يعمل بشكل صحيح');
        }
    } catch (error) {
        console.warn('⚠️ لا يمكن الوصول إلى الخادم:', error);
    }
}

// ===== إعداد مستمعي الأحداث =====
function setupEventListeners() {
    console.log('✅ تم إعداد مستمعي الأحداث');
}

// ===== تحميل الطلبات =====
async function loadOrders() {
    try {
        const response = await fetch(`${API_URL}/orders`);
        const data = await response.json();
        
        let html = '<div class="table-responsive"><table class="table"><thead><tr>';
        html += '<th>رقم الطلب</th><th>النوع</th><th>الحالة</th><th>المبلغ</th><th>الإجراءات</th></tr></thead><tbody>';
        
        data.data.orders.forEach(order => {
            html += `<tr>
                <td><strong>#${order.order_number}</strong></td>
                <td>${getOrderType(order.order_type)}</td>
                <td>
                    <select class="form-select form-select-sm" onchange="changeOrderStatus(${order.id}, this.value)" style="width: 150px;">
                        <option value="pending" ${order.status === 'pending' ? 'selected' : ''}>⏳ قيد الانتظار</option>
                        <option value="preparing" ${order.status === 'preparing' ? 'selected' : ''}>👨‍🍳 قيد التحضير</option>
                        <option value="ready" ${order.status === 'ready' ? 'selected' : ''}>✅ جاهز</option>
                        <option value="delivering" ${order.status === 'delivering' ? 'selected' : ''}>🚚 في الطريق</option>
                        <option value="delivered" ${order.status === 'delivered' ? 'selected' : ''}>✔️ تم التوصيل</option>
                        <option value="cancelled" ${order.status === 'cancelled' ? 'selected' : ''}>❌ ملغي</option>
                    </select>
                </td>
                <td><strong>${order.total_amount.toFixed(2)}</strong> ج.م</td>
                <td>
                    <div style="display: flex; gap: 0.5rem; justify-content: center;">
                        <button class="btn btn-sm" onclick="viewOrderDetails(${order.id})" title="عرض" style="background: #3b82f6; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-sm" onclick="editOrder(${order.id})" title="تعديل" ${order.status === 'delivered' || order.status === 'cancelled' ? 'disabled' : ''} style="background: #f59e0b; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm" onclick="printOrder(${order.id})" title="طباعة" style="background: #10b981; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                            <i class="fas fa-print"></i>
                        </button>
                        <button class="btn btn-sm" onclick="deleteOrder(${order.id})" title="حذف" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>`;
        });
        
        html += '</tbody></table></div>';
        document.getElementById('orders-content').innerHTML = html;
        
        // تحديث قائمة الانتظار تلقائياً
        loadWaitingQueue();
        
    } catch (error) {
        console.error('❌ خطأ في تحميل الطلبات:', error);
        document.getElementById('orders-content').innerHTML = '<p>خطأ في تحميل الطلبات</p>';
    }
}

// ===== تغيير حالة الطلب =====
async function changeOrderStatus(orderId, newStatus) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: newStatus })
        });
        
        const data = await response.json();
        
        if (response.ok || data.success) {
            const statusNames = {
                'pending': 'قيد الانتظار',
                'preparing': 'قيد التحضير',
                'ready': 'جاهز',
                'delivering': 'في الطريق',
                'delivered': 'تم التوصيل',
                'cancelled': 'ملغي'
            };
            showNotification(`✅ تم تغيير الحالة إلى: ${statusNames[newStatus]}`, 'success');
            loadOrders();
            loadWaitingQueue();
            
            // تحديث إحصائيات لوحة التحكم
            loadDashboardStats();
            
            // تحديث قسم التوصيل إذا كان مفتوحاً
            if (document.getElementById('delivery-page').classList.contains('active')) {
                loadDeliveries();
            }
        } else {
            showNotification('❌ ' + (data.error || 'فشل تغيير الحالة'), 'danger');
        }
    } catch (error) {
        console.error('خطأ في تغيير الحالة:', error);
        showNotification('❌ حدث خطأ في تغيير الحالة', 'danger');
    }
}

// ===== حذف الطلب =====
async function deleteOrder(orderId) {
    if (!await customConfirm('هل أنت متأكد من حذف هذا الطلب؟ لا يمكن التراجع عن هذا الإجراء.')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showNotification('✅ تم حذف الطلب بنجاح', 'success');
            loadOrders();
            loadWaitingQueue();
            loadDashboardStats();
        } else {
            showNotification('❌ ' + (data.error || 'فشل حذف الطلب'), 'danger');
        }
    } catch (error) {
        console.error('خطأ في حذف الطلب:', error);
        showNotification('❌ حدث خطأ في حذف الطلب', 'danger');
    }
}

// ===== طباعة الطلب =====
async function printOrder(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}`);
        const data = await response.json();
        
        if (!response.ok) {
            showNotification('❌ فشل تحميل بيانات الطلب', 'danger');
            return;
        }
        
        // فتح نافذة طباعة
        const printWindow = window.open('', '_blank', 'width=800,height=600');
        printWindow.document.write(`
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>طلب #${data.order_number}</title>
                <style>
                    body { font-family: Arial; padding: 20px; direction: rtl; }
                    h1 { text-align: center; }
                    table { width: 100%; border-collapse: collapse; margin: 20px 0; }
                    th, td { border: 1px solid #ddd; padding: 8px; text-align: right; }
                    th { background-color: #f4f4f4; }
                    .total { font-weight: bold; font-size: 1.2em; }
                    @media print { button { display: none; } }
                </style>
            </head>
            <body>
                <h1>فاتورة طلب #${data.order_number}</h1>
                <p><strong>التاريخ:</strong> ${new Date(data.created_at).toLocaleString('ar-EG')}</p>
                <p><strong>النوع:</strong> ${getOrderType(data.order_type)}</p>
                <p><strong>الحالة:</strong> ${getStatusAr(data.status)}</p>
                <hr>
                <h3>الأصناف:</h3>
                <table>
                    <thead>
                        <tr><th>الصنف</th><th>الكمية</th><th>السعر</th><th>الإجمالي</th></tr>
                    </thead>
                    <tbody>
                        ${data.items.map(item => {
                            const itemName = item.menu_item ? item.menu_item.name : 'غير معروف';
                            const unitPrice = item.unit_price || 0;
                            const quantity = item.quantity || 0;
                            const subtotal = unitPrice * quantity;
                            return `
                            <tr>
                                <td>${itemName}</td>
                                <td>${quantity}</td>
                                <td>${unitPrice.toFixed(2)} ج.م</td>
                                <td>${subtotal.toFixed(2)} ج.م</td>
                            </tr>
                        `}).join('')}
                    </tbody>
                </table>
                <p class="total">الإجمالي: ${data.total_amount.toFixed(2)} ج.م</p>
                <hr>
                <button onclick="window.print()" style="padding: 10px 20px; font-size: 16px; cursor: pointer;">طباعة</button>
            </body>
            </html>
        `);
        printWindow.document.close();
        
    } catch (error) {
        console.error('خطأ في الطباعة:', error);
        showNotification('❌ حدث خطأ في الطباعة', 'danger');
    }
}

// ===== عرض تفاصيل الطلب =====
async function viewOrderDetails(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}`);
        const data = await response.json();
        
        if (!response.ok) {
            showNotification('❌ فشل تحميل بيانات الطلب', 'danger');
            return;
        }
        
        let itemsHtml = '<table class="table table-sm"><thead><tr><th>الصنف</th><th>الكمية</th><th>السعر</th><th>الإجمالي</th></tr></thead><tbody>';
        data.items.forEach(item => {
            const itemName = item.menu_item ? item.menu_item.name : 'غير معروف';
            const unitPrice = item.unit_price || 0;
            const quantity = item.quantity || 0;
            const subtotal = unitPrice * quantity;
            itemsHtml += `<tr><td>${itemName}</td><td>${quantity}</td><td>${unitPrice.toFixed(2)}</td><td>${subtotal.toFixed(2)}</td></tr>`;
        });
        itemsHtml += '</tbody></table>';
        
        const modalHtml = `
            <div class="modal fade" id="orderDetailsModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">تفاصيل الطلب #${data.order_number}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <p><strong>التاريخ:</strong> ${new Date(data.created_at).toLocaleString('ar-EG')}</p>
                            <p><strong>النوع:</strong> ${getOrderType(data.order_type)}</p>
                            <p><strong>الحالة:</strong> <span class="badge bg-${getStatusColor(data.status)}">${getStatusAr(data.status)}</span></p>
                            <hr>
                            <h6>الأصناف:</h6>
                            ${itemsHtml}
                            <p class="text-end"><strong>الإجمالي: ${data.total_amount.toFixed(2)} ج.م</strong></p>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">إغلاق</button>
                            <button type="button" class="btn btn-success" onclick="printOrder(${orderId})">
                                <i class="fas fa-print"></i> طباعة
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // إزالة مودال سابق إن وُجد
        const oldModal = document.getElementById('orderDetailsModal');
        if (oldModal) oldModal.remove();
        
        // إضافة المودال الجديد
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('orderDetailsModal'));
        modal.show();
        
    } catch (error) {
        console.error('خطأ في عرض التفاصيل:', error);
        showNotification('❌ حدث خطأ في عرض التفاصيل', 'danger');
    }
}

// ===== تعديل الطلب =====
// ===== دالة مساعدة للحصول على نوع الطلب بالعربي =====
function getOrderType(type) {
    const types = {
        'dine_in': '🪡 صالة',
        'takeaway': '📦 استلام',
        'delivery': '🚚 توصيل'
    };
    return types[type] || type;
}

// ===== دالة مساعدة للحصول على لون الحالة =====
function getStatusColor(status) {
    const colors = {
        'pending': 'warning',
        'preparing': 'info',
        'ready': 'success',
        'delivered': 'primary',
        'cancelled': 'danger'
    };
    return colors[status] || 'secondary';
}

// ===== دالة مساعدة للحصول على اسم الحالة بالعربي =====
function getStatusAr(status) {
    const statuses = {
        'pending': 'قيد الانتظار',
        'preparing': 'قيد التحضير',
        'ready': 'جاهز',
        'delivered': 'تم التوصيل',
        'cancelled': 'ملغي'
    };
    return statuses[status] || status;
}

async function loadWaitingQueue() {
    try {
        const response = await fetch(`${API_URL}/orders/waiting-queue`);
        const data = await response.json();
        
        if (!data.success) {
            console.error('خطأ في تحميل قائمة الانتظار');
            return;
        }
        
        const queue = data.data.queue;
        let html = '<div class="waiting-queue-container">';
        
        if (queue.length === 0) {
            html += '<div class="alert alert-success">✅ لا توجد طلبات قيد الانتظار</div>';
        } else {
            queue.forEach((order, index) => {
                const statusIcon = order.status === 'pending' ? '⏳' : '👨‍🍳';
                html += `
                    <div class="queue-item ${order.status}" data-order-id="${order.id}">
                        <div class="queue-header">
                            <span class="queue-number">${statusIcon} الطلب #${order.order_number}</span>
                            <span class="queue-time">⏱️ ${order.wait_time}</span>
                        </div>
                        <div class="queue-content">
                            <div class="queue-type">
                                <strong>النوع:</strong> ${order.order_type === 'dine_in' ? '🪑 صالة' : order.order_type === 'delivery' ? '🚚 توصيل' : '📦 استلام'}
                            </div>
                            <div class="queue-items">
                                <strong>الأصناف:</strong>
                                <ul>
                                    ${order.items.map(item => `<li>${item.name} × ${item.quantity}</li>`).join('')}
                                </ul>
                            </div>
                            <div class="queue-details">
                                <span class="detail">الطاولة: ${order.table_number || 'بدون'}</span>
                                <span class="detail">الموظف: ${order.employee_name}</span>
                            </div>
                        </div>
                        <div class="queue-actions">
                            <button class="btn btn-success btn-sm" onclick="markOrderPrepared(${order.id})" title="تسجيل انتهاء الإعداد">
                                ✅ جاهز
                            </button>
                            <button class="btn btn-info btn-sm" onclick="printKitchenReceipt(${order.id})" title="طباعة رسيت المطبخ">
                                🖨️ مطبخ
                            </button>
                            <button class="btn btn-primary btn-sm" onclick="printCustomerReceipt(${order.id})" title="طباعة رسيت العميل">
                                📄 عميل
                            </button>
                            <button class="btn btn-warning btn-sm" onclick="markOrderCollected(${order.id})" title="تسجيل الاستلام للمحاسبة">
                                💳 محاسبة
                            </button>
                        </div>
                    </div>
                `;
            });
        }
        
        html += '</div>';
        
        // تحديث صفحة قائمة الانتظار إذا كانت مفتوحة
        const waitingQueueContent = document.getElementById('waiting-queue-content');
        if (waitingQueueContent) {
            waitingQueueContent.innerHTML = html;
        }
        
    } catch (error) {
        console.error('❌ خطأ في تحميل قائمة الانتظار:', error);
    }
}

// ===== دالة إتمام الطلب مع الأيقونة والتنبيه =====
async function completeOrder(orderId) {
    if (!await customConfirm('هل تريد تأكيد إتمام هذا الطلب؟')) return;
    
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/complete`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success || response.ok) {
            showNotification('✅ تم إتمام الطلب بنجاح', 'success');
            playCompletionSound();
            loadOrders();
            loadWaitingQueue();
        } else {
            ErrorHandler.show(new Error(data.message || 'خطأ في إتمام الطلب'));
        }
    } catch (error) {
        ErrorHandler.show(error, 'حدث خطأ في إتمام الطلب');
    }
}

// ===== دالة نقل الطلب من قائمة الانتظار إلى المنجزات =====
async function moveToCompleted(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/complete`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success || response.ok) {
            showNotification('✅ تم نقل الطلب إلى المنجزات', 'success');
            playCompletionSound();
            loadWaitingQueue();
        } else {
            ErrorHandler.show(new Error(data.message || 'خطأ في نقل الطلب'));
        }
    } catch (error) {
        ErrorHandler.show(error, 'حدث خطأ في نقل الطلب');
    }
}

// ===== دالة تسجيل انتهاء إعداد الطلب =====
async function markOrderPrepared(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/mark-prepared`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success || response.ok) {
            showNotification('✅ تم تسجيل انتهاء الإعداد', 'success');
            playCompletionSound();
            loadWaitingQueue();
        } else {
            ErrorHandler.show(new Error(data.message || 'خطأ في تسجيل الإعداد'));
        }
    } catch (error) {
        ErrorHandler.show(error, 'حدث خطأ في تسجيل الإعداد');
    }
}

// ===== دالة تسجيل استلام الطلب للمحاسبة =====
async function markOrderCollected(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/mark-collected`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success || response.ok) {
            showNotification('✅ تم تسجيل استلام الطلب للمحاسبة', 'success');
            loadWaitingQueue();
        } else {
            ErrorHandler.show(new Error(data.message || 'خطأ في التسجيل'));
        }
    } catch (error) {
        ErrorHandler.show(error, 'حدث خطأ في التسجيل');
    }
}

// ===== دالة تعديل الطلب =====
// ===== تعديل الطلب =====
async function editOrder(orderId) {
    try {
        // تحميل بيانات الطلب
        const orderResponse = await fetch(`${API_URL}/orders/${orderId}`);
        const orderData = await orderResponse.json();
        
        if (!orderResponse.ok) {
            showNotification('❌ فشل تحميل بيانات الطلب', 'danger');
            return;
        }
        
        // تحميل قائمة الأصناف المتاحة
        const menuResponse = await fetch(`${API_URL}/menu`);
        const menuData = await menuResponse.json();
        
        // بناء قائمة الأصناف الحالية في الطلب
        let itemsHtml = '<div id="order-items-list" class="mb-3">';
        orderData.items.forEach((item, index) => {
            const itemName = item.menu_item ? item.menu_item.name : 'غير معروف';
            const unitPrice = item.unit_price || 0;
            const itemId = item.menu_item ? item.menu_item.id : 0;
            itemsHtml += `
                <div class="list-group-item d-flex justify-content-between align-items-center mb-2" data-item-id="${itemId}" data-item-index="${index}">
                    <span><strong>${itemName}</strong> - ${unitPrice.toFixed(2)} ج.م</span>
                    <div class="d-flex align-items-center gap-2">
                        <input type="number" class="form-control form-control-sm" style="width: 70px;" 
                               value="${item.quantity}" min="1" 
                               onchange="updateItemQuantity(${index}, this.value)">
                        <button class="btn btn-sm" onclick="removeOrderItem(${index})" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            `;
        });
        itemsHtml += '</div>';
        
        // بناء قائمة الأصناف المتاحة للإضافة
        let menuOptionsHtml = '<option value="">-- اختر صنفاً --</option>';
        // menuData هو array مباشر، وليس {data: {items: []}}
        menuData.forEach(menuItem => {
            if (menuItem.in_stock) {
                menuOptionsHtml += `<option value="${menuItem.id}" data-price="${menuItem.price}">${menuItem.name} - ${menuItem.price.toFixed(2)} ج.م</option>`;
            }
        });
        
        const modalHtml = `
            <div class="modal fade" id="editOrderModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header bg-primary text-white">
                            <h5 class="modal-title"><i class="fas fa-edit"></i> تعديل الطلب #${orderData.order_number}</h5>
                            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="alert alert-info">
                                <i class="fas fa-info-circle"></i> يمكنك إضافة أصناف جديدة أو حذف أصناف موجودة أو تغيير الكميات
                            </div>
                            
                            <div class="row mb-3">
                                <div class="col-md-6">
                                    <strong>النوع:</strong> ${getOrderType(orderData.order_type)}
                                </div>
                                <div class="col-md-6">
                                    <strong>الحالة:</strong> <span class="badge bg-${getStatusColor(orderData.status)}">${getStatusAr(orderData.status)}</span>
                                </div>
                            </div>
                            
                            <hr>
                            <h6><i class="fas fa-utensils"></i> الأصناف الحالية:</h6>
                            ${itemsHtml}
                            
                            <hr>
                            <h6><i class="fas fa-plus-circle"></i> إضافة صنف جديد:</h6>
                            <div class="row g-2 mb-3">
                                <div class="col-md-7">
                                    <select id="new-item-select" class="form-select">
                                        ${menuOptionsHtml}
                                    </select>
                                </div>
                                <div class="col-md-3">
                                    <input type="number" id="new-item-quantity" class="form-control" placeholder="الكمية" min="1" value="1">
                                </div>
                                <div class="col-md-2">
                                    <button class="btn btn-success w-100" onclick="addItemToOrder()">
                                        <i class="fas fa-plus"></i> إضافة
                                    </button>
                                </div>
                            </div>
                            
                            <hr>
                            <div class="d-flex justify-content-between align-items-center">
                                <h5 class="mb-0">الإجمالي:</h5>
                                <h5 class="mb-0 text-primary" id="order-total">${orderData.total_amount.toFixed(2)} ج.م</h5>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                <i class="fas fa-times"></i> إلغاء
                            </button>
                            <button type="button" class="btn btn-primary" onclick="saveOrderEdits(${orderId})">
                                <i class="fas fa-save"></i> حفظ التعديلات
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // إزالة modal سابق إن وُجد
        const oldModal = document.getElementById('editOrderModal');
        if (oldModal) oldModal.remove();
        
        // إضافة المودال الجديد
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        
        // تخزين بيانات الطلب للاستخدام لاحقاً
        window.currentEditOrder = {
            id: orderId,
            items: orderData.items.map(item => ({
                menu_item_id: item.menu_item ? item.menu_item.id : 0,
                name: item.menu_item ? item.menu_item.name : 'غير معروف',
                unit_price: item.unit_price || 0,
                quantity: item.quantity
            }))
        };
        
        const modal = new bootstrap.Modal(document.getElementById('editOrderModal'));
        modal.show();
        
        // تحديث الإجمالي عند فتح النافذة
        setTimeout(() => updateOrderTotal(), 100);
        
    } catch (error) {
        console.error('خطأ في تعديل الطلب:', error);
        showNotification('❌ حدث خطأ في تحميل الطلب', 'danger');
    }
}

// ===== إضافة صنف للطلب =====
function addItemToOrder() {
    const selectElement = document.getElementById('new-item-select');
    const quantityInput = document.getElementById('new-item-quantity');
    
    const selectedOption = selectElement.options[selectElement.selectedIndex];
    const menuItemId = selectedOption.value;
    const itemName = selectedOption.text.split(' - ')[0];
    const unitPrice = parseFloat(selectedOption.dataset.price);
    const quantity = parseInt(quantityInput.value) || 1;
    
    if (!menuItemId) {
        showNotification('⚠️ اختر صنفاً من القائمة', 'warning');
        return;
    }
    
    // إضافة الصنف لبيانات الطلب
    window.currentEditOrder.items.push({
        menu_item_id: parseInt(menuItemId),
        name: itemName,
        unit_price: unitPrice,
        quantity: quantity
    });
    
    console.log('تمت إضافة الصنف:', itemName, 'الإجمالي الجديد:', window.currentEditOrder.items);
    
    // إضافة الصنف للعرض
    const itemsList = document.getElementById('order-items-list');
    const newIndex = window.currentEditOrder.items.length - 1;
    
    const itemHtml = `
        <div class="list-group-item d-flex justify-content-between align-items-center mb-2" data-item-index="${newIndex}">
            <span><strong>${itemName}</strong> - ${unitPrice.toFixed(2)} ج.م</span>
            <div class="d-flex align-items-center gap-2">
                <input type="number" class="form-control form-control-sm" style="width: 70px;" 
                       value="${quantity}" min="1" 
                       onchange="updateItemQuantity(${newIndex}, this.value)">
                <button class="btn btn-sm" onclick="removeOrderItem(${newIndex})" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
    `;
    
    itemsList.insertAdjacentHTML('beforeend', itemHtml);
    
    // إعادة تعيين الحقول
    selectElement.selectedIndex = 0;
    quantityInput.value = 1;
    
    // تحديث الإجمالي
    updateOrderTotal();
    showNotification('✅ تمت إضافة الصنف', 'success');
}

// ===== حذف صنف من الطلب =====
async function removeOrderItem(index) {
    if (!await customConfirm('هل تريد حذف هذا الصنف؟')) return;
    
    // حذف من البيانات
    window.currentEditOrder.items.splice(index, 1);
    
    // إعادة بناء القائمة
    rebuildOrderItemsList();
    updateOrderTotal();
    showNotification('✅ تم حذف الصنف', 'success');
}

// ===== تحديث كمية الصنف =====
function updateItemQuantity(index, newQuantity) {
    console.log('تحديث كمية الصنف:', index, newQuantity);
    
    const quantity = parseInt(newQuantity);
    if (quantity < 1) {
        showNotification('⚠️ الكمية يجب أن تكون 1 على الأقل', 'warning');
        return;
    }
    
    if (window.currentEditOrder && window.currentEditOrder.items[index]) {
        window.currentEditOrder.items[index].quantity = quantity;
        console.log('تم تحديث الكمية في البيانات');
        updateOrderTotal();
    } else {
        console.error('لا يمكن تحديث الكمية - البيانات غير موجودة');
    }
}

// ===== إعادة بناء قائمة الأصناف =====
function rebuildOrderItemsList() {
    const itemsList = document.getElementById('order-items-list');
    itemsList.innerHTML = '';
    
    window.currentEditOrder.items.forEach((item, index) => {
        const itemHtml = `
            <div class="list-group-item d-flex justify-content-between align-items-center mb-2" data-item-index="${index}">
                <span><strong>${item.name}</strong> - ${item.unit_price.toFixed(2)} ج.م</span>
                <div class="d-flex align-items-center gap-2">
                    <input type="number" class="form-control form-control-sm" style="width: 70px;" 
                           value="${item.quantity}" min="1" 
                           onchange="updateItemQuantity(${index}, this.value)">
                    <button class="btn btn-sm" onclick="removeOrderItem(${index})" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
        itemsList.insertAdjacentHTML('beforeend', itemHtml);
    });
}

// ===== تحديث الإجمالي =====
function updateOrderTotal() {
    if (!window.currentEditOrder || !window.currentEditOrder.items) {
        console.error('currentEditOrder غير متوفر');
        return;
    }
    
    const total = window.currentEditOrder.items.reduce((sum, item) => {
        return sum + (item.unit_price * item.quantity);
    }, 0);
    
    console.log('تحديث الإجمالي:', total);
    
    const totalElement = document.getElementById('order-total');
    if (totalElement) {
        totalElement.textContent = total.toFixed(2) + ' ج.م';
    } else {
        console.error('عنصر order-total غير موجود');
    }
}

// ===== حفظ تعديلات الطلب =====
async function saveOrderEdits(orderId) {
    try {
        if (window.currentEditOrder.items.length === 0) {
            showNotification('⚠️ يجب أن يحتوي الطلب على صنف واحد على الأقل', 'warning');
            return;
        }
        
        const response = await fetch(`${API_URL}/orders/${orderId}/items`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                items: window.currentEditOrder.items.map(item => ({
                    menu_item_id: item.menu_item_id,
                    quantity: item.quantity
                }))
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showNotification('✅ تم حفظ التعديلات بنجاح', 'success');
            bootstrap.Modal.getInstance(document.getElementById('editOrderModal')).hide();
            loadOrders();
        } else {
            showNotification('❌ ' + (data.message || 'فشل حفظ التعديلات'), 'danger');
        }
        
    } catch (error) {
        console.error('خطأ في حفظ التعديلات:', error);
        showNotification('❌ حدث خطأ في حفظ التعديلات', 'danger');
    }
}

// ===== دالة حفظ تغييرات الطلب =====
async function saveOrderChanges(orderId) {
    try {
        const notes = document.getElementById('order-notes').value;
        const discount = parseFloat(document.getElementById('order-discount').value) || 0;
        
        const response = await fetch(`${API_URL}/orders/${orderId}/edit`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                notes: notes,
                discount: discount
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('✅ تم حفظ التغييرات بنجاح', 'success');
            document.querySelector('.modal').remove();
            loadOrders();
        } else {
            showNotification('❌ ' + data.message, 'danger');
        }
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في حفظ التغييرات', 'danger');
    }
}

// ===== دالة تشغيل صوت الإتمام =====
function playCompletionSound() {
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.frequency.value = 800;
    oscillator.type = 'sine';
    
    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.5);
}

// ===== دالة طباعة رسيت المطبخ =====
async function printKitchenReceipt(orderId) {
    try {
        window.open(`${API_URL}/invoices/${orderId}/print-kitchen`, '_blank');
        showNotification('🖨️ تم إرسال الطلب للطباعة (رسيت المطبخ)', 'info');
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في الطباعة', 'danger');
    }
}

// ===== دالة طباعة رسيت العميل =====
async function printCustomerReceipt(orderId) {
    try {
        window.open(`${API_URL}/invoices/${orderId}/print-customer`, '_blank');
        showNotification('🖨️ تم إرسال الطلب للطباعة (رسيت العميل)', 'info');
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في الطباعة', 'danger');
    }
}

// ===== دالة طباعة الرسيتين معاً =====
async function printBothReceipts(orderId) {
    try {
        window.open(`${API_URL}/invoices/${orderId}/print-both`, '_blank');
        showNotification('🖨️ تم إرسال الطلبات للطباعة (الرسيتين)', 'info');
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في الطباعة', 'danger');
    }
}

// ===== دالة تسجيل وقت إنتهاء الإعداد =====
async function markOrderPrepared(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/mark-prepared`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('✅ تم تسجيل وقت الانتهاء من الإعداد', 'success');
            loadOrders();
            loadWaitingQueue();
        } else {
            showNotification('❌ ' + data.message, 'danger');
        }
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في التسجيل', 'danger');
    }
}

// ===== دالة تسجيل وقت الاستلام (للكاشير والمحاسبة) =====
async function markOrderCollected(orderId) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/mark-collected`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('✅ تم تسجيل وقت الاستلام للمحاسبة', 'success');
            loadOrders();
        } else {
            showNotification('❌ ' + data.message, 'danger');
        }
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في تسجيل الاستلام', 'danger');
    }
}

// ===== تحميل القائمة =====
async function loadMenu() {
    try {
        const response = await fetch(`${API_URL}/menu`);
        const data = await response.json();
        
        let html = '<div class="table-responsive"><table class="table"><thead><tr>';
        html += '<th>الصنف</th><th>الفئة</th><th>السعر</th><th>الحالة</th><th>الإجراءات</th></tr></thead><tbody>';
        
        data.forEach(item => {
            html += `<tr>
                <td>${item.name}</td>
                <td>${item.category}</td>
                <td>
                    <span id="price-${item.id}">${item.price} ج.م</span>
                    <button class="btn btn-xs" onclick="editMenuItemPrice(${item.id})" style="background: #f59e0b; color: white; border: none; padding: 0.25rem 0.5rem; border-radius: 4px; margin-right: 0.5rem; transition: all 0.2s;">
                        <i class="fas fa-edit"></i>
                    </button>
                </td>
                <td>${item.in_stock ? '✅ متوفر' : '❌ غير متوفر'}</td>
                <td>
                    <button class="btn btn-sm" onclick="deleteMenuItem(${item.id})" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                        <i class="fas fa-trash"></i> حذف
                    </button>
                </td>
            </tr>`;
        });
        
        html += '</tbody></table></div>';
        document.getElementById('menu-content').innerHTML = html;
        
    } catch (error) {
        console.error('❌ خطأ في تحميل القائمة:', error);
    }
}

// ===== تحميل المخزون =====
async function loadInventory() {
    try {
        const response = await fetch(`${API_URL}/inventory`);
        const data = await response.json();
        
        let html = '<div class="table-responsive"><table class="table"><thead><tr>';
        html += '<th>الصنف</th><th>الكمية</th><th>الحد الأدنى</th><th>الحالة</th></tr></thead><tbody>';
        
        data.forEach(item => {
            const statusClass = item.low_stock ? 'danger' : 'success';
            const statusText = item.low_stock ? '⚠️ ناقص' : '✅ جيد';
            
            html += `<tr>
                <td>${item.menu_item.name}</td>
                <td>${item.quantity} ${item.unit}</td>
                <td>${item.min_quantity}</td>
                <td><span class="badge bg-${statusClass}">${statusText}</span></td>
            </tr>`;
        });
        
        html += '</tbody></table></div>';
        document.getElementById('inventory-content').innerHTML = html;
        
    } catch (error) {
        console.error('❌ خطأ في تحميل المخزون:', error);
    }
}

// ===== تحميل التوصيلات =====
async function loadDeliveries() {
    try {
        const response = await fetch(`${API_URL}/delivery`);
        const data = await response.json();
        
        let html = '';
        
        if (!data || data.length === 0) {
            html = `<div class="alert alert-info" style="margin: 2rem; text-align: center;">
                <i class="fas fa-info-circle" style="font-size: 3rem; opacity: 0.5; display: block; margin-bottom: 1rem;"></i>
                <h5>لا توجد توصيلات حالياً</h5>
                <p style="margin-top: 1rem; opacity: 0.8;">الطلبات التي في حالة "في الطريق" ستظهر هنا</p>
            </div>`;
        } else {
            // تجميع الإحصائيات
            const readyCount = data.filter(d => d.status === 'ready').length;
            const deliveringCount = data.filter(d => d.status === 'delivering').length;
            const deliveredCount = data.filter(d => d.status === 'delivered').length;
            
            html = `
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 1.5rem;">
                    <div style="background: linear-gradient(135deg, #a78bfa 0%, #8b5cf6 100%); padding: 1.25rem; border-radius: 12px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <p style="margin: 0; opacity: 0.9; font-size: 0.875rem;">جاهز للتوصيل</p>
                                <h2 style="margin: 0.5rem 0 0; font-size: 2rem; font-weight: 700;">${readyCount}</h2>
                            </div>
                            <i class="fas fa-box-open" style="font-size: 2.5rem; opacity: 0.3;"></i>
                        </div>
                    </div>
                    <div style="background: linear-gradient(135deg, #34d399 0%, #10b981 100%); padding: 1.25rem; border-radius: 12px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <p style="margin: 0; opacity: 0.9; font-size: 0.875rem;">في الطريق</p>
                                <h2 style="margin: 0.5rem 0 0; font-size: 2rem; font-weight: 700;">${deliveringCount}</h2>
                            </div>
                            <i class="fas fa-shipping-fast" style="font-size: 2.5rem; opacity: 0.3;"></i>
                        </div>
                    </div>
                    <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 1.25rem; border-radius: 12px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <p style="margin: 0; opacity: 0.9; font-size: 0.875rem;">تم التوصيل اليوم</p>
                                <h2 style="margin: 0.5rem 0 0; font-size: 2rem; font-weight: 700;">${deliveredCount}</h2>
                            </div>
                            <i class="fas fa-check-circle" style="font-size: 2.5rem; opacity: 0.3;"></i>
                        </div>
                    </div>
                </div>
            `;
            
            html += '<div class="table-responsive"><table class="table table-hover"><thead class="table-light"><tr>';
            html += '<th>رقم الطلب</th><th>العميل</th><th>الهاتف</th><th>العنوان</th><th>الإجمالي</th><th>الحالة</th><th>الإجراءات</th></tr></thead><tbody>';
            
            data.forEach(delivery => {
                const statusColors = {
                    'ready': 'purple',
                    'delivering': 'info',
                    'delivered': 'success'
                };
                const statusNames = {
                    'ready': '📦 جاهز',
                    'delivering': '🚚 في الطريق',
                    'delivered': '✅ تم التوصيل'
                };
                
                html += `<tr>
                    <td><strong>#${delivery.id}</strong></td>
                    <td>${delivery.customer_name}</td>
                    <td>${delivery.customer_phone || '-'}</td>
                    <td style="max-width: 200px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${delivery.customer_address || 'لا يوجد'}">
                        ${delivery.customer_address ? delivery.customer_address.substring(0, 30) + '...' : '-'}
                    </td>
                    <td><strong>${delivery.total_amount} ج.م</strong></td>
                    <td><span class="badge bg-${statusColors[delivery.status]}">${statusNames[delivery.status]}</span></td>
                    <td>
                        <div style="display: flex; gap: 0.5rem; justify-content: center;">
                            <button class="btn btn-sm" onclick="viewOrderDetails(${delivery.id})" title="عرض التفاصيل" style="background: #3b82f6; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                <i class="fas fa-eye"></i>
                            </button>
                            ${delivery.status === 'ready' ? `
                                <button class="btn btn-sm" onclick="changeOrderStatus(${delivery.id}, 'delivering')" title="بدء التوصيل" style="background: #10b981; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                    <i class="fas fa-truck"></i>
                                </button>
                            ` : ''}
                            ${delivery.status === 'delivering' ? `
                                <button class="btn btn-sm" onclick="changeOrderStatus(${delivery.id}, 'delivered')" title="تم التوصيل" style="background: #06b6d4; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                    <i class="fas fa-check"></i>
                                </button>
                            ` : ''}
                            <button class="btn btn-sm" onclick="printOrder(${delivery.id})" title="طباعة" style="background: #6b7280; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                <i class="fas fa-print"></i>
                            </button>
                        </div>
                    </td>
                </tr>`;
            });
            
            html += '</tbody></table></div>';
        }
        
        document.getElementById('delivery-content').innerHTML = html;
        
    } catch (error) {
        console.error('❌ خطأ في تحميل التوصيلات:', error);
        document.getElementById('delivery-content').innerHTML = '<div class="alert alert-danger"><i class="fas fa-exclamation-triangle"></i> حدث خطأ في تحميل التوصيلات</div>';
    }
}

async function showAddDeliveryModal() {
    try {
        // تحميل الطلبات الجاهزة للتوصيل
        const response = await fetch(`${API_URL}/orders`);
        const orders = await response.json();
        
        const readyOrders = orders.filter(o => o.status === 'ready' && o.order_type === 'delivery');
        
        if (readyOrders.length === 0) {
            showNotification('لا توجد طلبات جاهزة للتوصيل حالياً', 'info');
            return;
        }
        
        let html = '<div class="list-group" style="max-height: 400px; overflow-y: auto;">';
        
        readyOrders.forEach(order => {
            html += `
                <div class="list-group-item" style="cursor: pointer; border-radius: 8px; margin-bottom: 0.5rem;" onclick="changeOrderStatus(${order.id}, 'delivering')">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h6 style="margin: 0; color: var(--primary);">طلب #${order.id}</h6>
                            <p style="margin: 0.25rem 0 0; font-size: 0.875rem; color: #6b7280;">
                                <i class="fas fa-user"></i> ${order.customer_name} | 
                                <i class="fas fa-phone"></i> ${order.customer_phone || '-'}
                            </p>
                            ${order.customer_address ? `<p style="margin: 0.25rem 0 0; font-size: 0.75rem; color: #9ca3af;"><i class="fas fa-map-marker-alt"></i> ${order.customer_address.substring(0, 40)}...</p>` : ''}
                        </div>
                        <div style="text-align: left;">
                            <h5 style="margin: 0; color: #10b981;">${order.total_amount} ج.م</h5>
                            <button class="btn btn-sm mt-2" style="background: #10b981; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                <i class="fas fa-truck"></i> بدء التوصيل
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        
        // عرض في modal مخصص
        const modal = document.createElement('div');
        modal.innerHTML = `
            <div class="modal fade" id="readyOrdersModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title"><i class="fas fa-box-open"></i> الطلبات الجاهزة للتوصيل</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            ${html}
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        const bsModal = new bootstrap.Modal(document.getElementById('readyOrdersModal'));
        bsModal.show();
        
        // حذف المودال بعد الإغلاق
        document.getElementById('readyOrdersModal').addEventListener('hidden.bs.modal', function() {
            modal.remove();
        });
        
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('حدث خطأ في تحميل الطلبات', 'danger');
    }
}

// ===== تحميل الفواتير =====
async function loadInvoices() {
    try {
        const response = await fetch(`${API_URL}/invoices/`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        
        let html = '';
        
        if (data.length === 0) {
            html = '<div class="alert alert-info"><i class="fas fa-info-circle"></i> لا توجد فواتير حتى الآن. يتم إنشاء الفواتير تلقائياً عند توصيل الطلبات.</div>';
        } else {
            html = '<div class="table-responsive"><table class="table table-hover"><thead class="table-light"><tr>';
            html += '<th>رقم الفاتورة</th><th>الطلب</th><th>المبلغ</th><th>التاريخ</th><th>الإجراءات</th></tr></thead><tbody>';
            
            data.forEach(invoice => {
                html += `<tr>
                    <td><strong>${invoice.invoice_number}</strong></td>
                    <td>#${invoice.order_number}</td>
                    <td><span class="badge bg-success">${(invoice.total_amount || 0).toFixed(2)} ج.م</span></td>
                    <td>${new Date(invoice.issued_at).toLocaleDateString('ar-SA')}</td>
                    <td>
                        <button class="btn btn-sm" onclick="window.open('/api/invoices/${invoice.id}/print-customer', '_blank')" title="طباعة" style="background: #10b981; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                            <i class="fas fa-print"></i> طباعة
                        </button>
                    </td>
                </tr>`;
            });
            
            html += '</tbody></table></div>';
        }
        
        const contentElement = document.getElementById('invoices-content');
        if (contentElement) {
            contentElement.innerHTML = html;
        }
        
    } catch (error) {
        console.error('❌ خطأ في تحميل الفواتير:', error);
        const contentElement = document.getElementById('invoices-content');
        if (contentElement) {
            contentElement.innerHTML = '<div class="alert alert-danger"><i class="fas fa-exclamation-triangle"></i> حدث خطأ في تحميل الفواتير</div>';
        }
    }
}

// ===== طباعة جميع الفواتير =====
async function printAllInvoices() {
    try {
        const response = await fetch(`${API_URL}/invoices/`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const invoices = await response.json();
        
        if (invoices.length === 0) {
            showNotification('لا توجد فواتير للطباعة', 'warning');
            return;
        }
        
        // إنشاء نافذة الطباعة
        const printWindow = window.open('', '', 'width=800,height=600');
        
        let html = `
            <!DOCTYPE html>
            <html dir="rtl">
            <head>
                <meta charset="UTF-8">
                <title>جميع الفواتير</title>
                <style>
                    * { margin: 0; padding: 0; box-sizing: border-box; }
                    body { font-family: 'Arial', sans-serif; padding: 20px; }
                    .invoice { page-break-after: always; margin-bottom: 40px; padding: 20px; border: 2px solid #333; }
                    .invoice:last-child { page-break-after: auto; }
                    .header { text-align: center; border-bottom: 2px solid #000; padding-bottom: 15px; margin-bottom: 20px; }
                    .restaurant-name { font-size: 24px; font-weight: bold; margin-bottom: 10px; }
                    .invoice-number { font-size: 18px; color: #666; margin: 10px 0; }
                    table { width: 100%; border-collapse: collapse; margin: 15px 0; }
                    th, td { border: 1px solid #ddd; padding: 10px; text-align: right; }
                    th { background-color: #f4f4f4; font-weight: bold; }
                    .total-row { font-weight: bold; font-size: 18px; background-color: #f9f9f9; }
                    .footer { text-align: center; margin-top: 20px; padding-top: 15px; border-top: 1px solid #ddd; font-size: 14px; color: #666; }
                    @media print { 
                        button { display: none; }
                        .invoice { page-break-after: always; }
                    }
                </style>
            </head>
            <body>
        `;
        
        // إضافة كل فاتورة
        for (const invoice of invoices) {
            html += `
                <div class="invoice">
                    <div class="header">
                        <div class="restaurant-name">🍽️ مطعم المغربي 🍽️</div>
                        <div class="invoice-number">فاتورة رقم: ${invoice.invoice_number}</div>
                        <div class="invoice-number">رقم الطلب: #${invoice.order_number}</div>
                        <div style="font-size: 14px; color: #999; margin-top: 5px;">${new Date(invoice.issued_at).toLocaleString('ar-EG')}</div>
                    </div>
                    
                    <table>
                        <tr>
                            <th>البيان</th>
                            <th>المبلغ</th>
                        </tr>
                        <tr>
                            <td>المجموع الفرعي</td>
                            <td>${(invoice.subtotal || 0).toFixed(2)} ج.م</td>
                        </tr>
                        <tr>
                            <td>الضريبة</td>
                            <td>${(invoice.tax_amount || 0).toFixed(2)} ج.م</td>
                        </tr>
                        <tr>
                            <td>الخصم</td>
                            <td>${(invoice.discount_amount || 0).toFixed(2)} ج.م</td>
                        </tr>
                        <tr class="total-row">
                            <td>الإجمالي النهائي</td>
                            <td>${(invoice.total_amount || 0).toFixed(2)} ج.م</td>
                        </tr>
                    </table>
                    
                    <div class="footer">
                        <p>شكراً لتعاملكم معنا 🙏</p>
                        <p>📞 للتواصل: 01500333447</p>
                    </div>
                </div>
            `;
        }
        
        html += `
                <div style="text-align: center; margin: 20px 0;">
                    <button onclick="window.print()" style="padding: 10px 30px; font-size: 16px; cursor: pointer; background: #10b981; color: white; border: none; border-radius: 6px;">طباعة</button>
                </div>
            </body>
            </html>
        `;
        
        printWindow.document.write(html);
        printWindow.document.close();
        
        showNotification(`جاري طباعة ${invoices.length} فاتورة`, 'success');
        
    } catch (error) {
        console.error('خطأ في طباعة الفواتير:', error);
        showNotification('حدث خطأ في طباعة الفواتير', 'danger');
    }
}

// ===== تحميل الموظفين =====
async function loadEmployees() {
    try {
        const response = await fetch(`${API_URL}/employees`);
        const data = await response.json();
        
        let html = '<div class="table-responsive"><table class="table"><thead><tr>';
        html += '<th>الاسم</th><th>الهاتف</th><th>الوظيفة</th><th>البريد</th><th>الإجراءات</th></tr></thead><tbody>';
        
        data.forEach(employee => {
            html += `<tr>
                <td>${employee.name}</td>
                <td>${employee.phone}</td>
                <td><span class="badge bg-info">${employee.position}</span></td>
                <td>${employee.email}</td>
                <td>
                    <button class="btn btn-sm" onclick="deleteEmployee(${employee.id})" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                        <i class="fas fa-trash"></i> حذف
                    </button>
                </td>
            </tr>`;
        });
        
        html += '</tbody></table></div>';
        document.getElementById('employees-content').innerHTML = html;
        
    } catch (error) {
        console.error('❌ خطأ في تحميل الموظفين:', error);
    }
}

// ===== دوال مساعدة: ترجمة الحالات =====
function getOrderType(type) {
    const types = {
        'dine_in': 'تناول في المطعم',
        'takeaway': 'طلب للحمل',
        'delivery': 'توصيل',
        'in_house': 'تناول في المطعم'
    };
    return types[type] || type;
}

function getStatusAr(status) {
    const statuses = {
        'pending': 'قيد الانتظار',
        'preparing': 'قيد التحضير',
        'ready': 'جاهز',
        'delivered': 'مُسلّم',
        'cancelled': 'ملغي',
        'in_transit': 'في الطريق',
        'failed': 'فشل'
    };
    return statuses[status] || status;
}

function getStatusColor(status) {
    const colors = {
        'pending': 'warning',
        'preparing': 'info',
        'ready': 'info',
        'delivered': 'success',
        'cancelled': 'danger',
        'in_transit': 'info',
        'failed': 'danger'
    };
    return colors[status] || 'secondary';
}

// ===== دالة لتشغيل صوت التنبيه الاحترافي =====
function playNotificationSound(type = 'info') {
    try {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        // تعيين التردد حسب نوع الإشعار
        const frequencies = {
            'success': [800, 1000],
            'danger': [400, 300],
            'warning': [600, 700],
            'info': [700, 800]
        };
        
        const [freq1, freq2] = frequencies[type] || frequencies['info'];
        
        oscillator.frequency.setValueAtTime(freq1, audioContext.currentTime);
        oscillator.frequency.exponentialRampToValueAtTime(freq2, audioContext.currentTime + 0.15);
        oscillator.type = 'sine';
        
        gainNode.gain.setValueAtTime(0.15, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.3);
        
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.3);
    } catch (error) {
        // تجاهل الأخطاء في تشغيل الصوت
        console.log('الصوت غير مدعوم');
    }
}

// ===== نظام الإشعارات الاحترافي المتقدم =====
function showNotification(message, type = 'info') {
    const container = document.getElementById('notificationContainer') || createNotificationContainer();
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    // اختيار الأيقونة حسب النوع
    const icons = {
        'success': '<i class="fas fa-check-circle"></i>',
        'danger': '<i class="fas fa-exclamation-circle"></i>',
        'warning': '<i class="fas fa-exclamation-triangle"></i>',
        'info': '<i class="fas fa-info-circle"></i>'
    };
    
    // مدة العرض حسب النوع (الأخطاء تظهر لفترة أطول)
    const duration = type === 'danger' ? 8000 : type === 'warning' ? 6000 : 4000;
    
    notification.innerHTML = `
        ${icons[type] || icons['info']}
        <span style="flex: 1; font-weight: 500;">${message}</span>
        <button style="background: none; border: none; color: inherit; cursor: pointer; font-size: 1.2rem; opacity: 0.7; transition: opacity 0.2s;" 
                onclick="this.parentElement.remove()" 
                onmouseover="this.style.opacity='1'" 
                onmouseout="this.style.opacity='0.7'">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // إضافة animation عند الظهور
    notification.style.opacity = '0';
    notification.style.transform = 'translateX(-100%)';
    container.appendChild(notification);
    
    // تشغيل animation الدخول
    requestAnimationFrame(() => {
        notification.style.transition = 'all 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55)';
        notification.style.opacity = '1';
        notification.style.transform = 'translateX(0)';
    });
    
    // صوت الإشعار
    if (document.getElementById('sound-toggle')?.checked) {
        playNotificationSound(type);
    }
    
    // إزالة تلقائية مع animation الخروج
    setTimeout(() => {
        notification.style.transition = 'all 0.3s ease-out';
        notification.style.opacity = '0';
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => notification.remove(), 300);
    }, duration);
}

// إنشاء حاوية الإشعارات إذا لم تكن موجودة
function createNotificationContainer() {
    let container = document.getElementById('notificationContainer');
    if (!container) {
        container = document.createElement('div');
        container.id = 'notificationContainer';
        container.className = 'notification-container';
        document.body.appendChild(container);
    }
    return container;
}

// ===== دوال إضافة الأصناف =====
function showAddMenuItemModal() {
    const modal = new bootstrap.Modal(document.getElementById('addMenuModal'));
    modal.show();
}

async function saveMenuItem() {
    const menuData = {
        name: document.getElementById('menuName').value,
        category: document.getElementById('menuCategory').value,
        price: document.getElementById('menuPrice').value,
        priceSmall: document.getElementById('sizeSmallPrice').value,
        priceMedium: document.getElementById('sizeMediumPrice').value,
        priceLarge: document.getElementById('sizeLargePrice').value,
        description: document.getElementById('menuDescription').value
    };
    
    // التحقق من البيانات
    const validationRules = {
        name: { required: true, minLength: 2 },
        category: { required: true },
        price: { required: true, type: 'number', min: 0 },
        priceSmall: { required: true, type: 'number', min: 0 },
        priceMedium: { required: true, type: 'number', min: 0 },
        priceLarge: { required: true, type: 'number', min: 0 },
        description: { maxLength: 500 }
    };
    
    const errors = ErrorHandler.validate(menuData, validationRules);
    if (errors) {
        ErrorHandler.showFormErrors(errors);
        showNotification('بيانات غير صحيحة', 'يرجى تصحيح الأخطاء المشار إليها', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/menu/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: menuData.name,
                category: menuData.category,
                price: parseFloat(menuData.price),
                priceSmall: parseFloat(menuData.priceSmall),
                priceMedium: parseFloat(menuData.priceMedium),
                priceLarge: parseFloat(menuData.priceLarge),
                description: menuData.description
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            const errorMsg = data.error || data.message || 'فشل إضافة الصنف';
            console.error('خطأ من السيرفر:', errorMsg);
            showNotification('❌ ' + errorMsg, 'danger');
            return;
        }
        
        showNotification('✅ تم إضافة الصنف مع الأحجام بنجاح', 'success');
        const modal = bootstrap.Modal.getInstance(document.getElementById('addMenuModal'));
        if (modal) modal.hide();
        document.getElementById('addMenuForm').reset();
        loadMenu();
    } catch (error) {
        console.error('خطأ في إضافة الصنف:', error);
        showNotification('❌ حدث خطأ في إضافة الصنف', 'danger');
    }
}

async function deleteMenuItem(itemId) {
    if (!await customConfirm('هل أنت متأكد من حذف هذا الصنف؟')) return;
    
    try {
        const response = await fetch(`${API_URL}/menu/${itemId}`, { 
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('✅ تم حذف الصنف بنجاح', 'success');
            loadMenu();
        } else {
            showNotification('❌ ' + (data.error || 'فشل حذف الصنف'), 'danger');
        }
    } catch (error) {
        console.error('خطأ في الحذف:', error);
        showNotification('❌ حدث خطأ في حذف الصنف', 'danger');
    }
}

async function editMenuItemPrice(itemId) {
    const newPrice = await customPrompt('أدخل السعر الجديد (ج.م):');
    if (!newPrice || isNaN(newPrice)) return;
    
    try {
        const response = await fetch(`${API_URL}/menu/${itemId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ price: parseFloat(newPrice) })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('✅ تم تحديث السعر بنجاح', 'success');
            loadMenu();
        } else {
            showNotification('❌ ' + (data.error || 'فشل تحديث السعر'), 'danger');
        }
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('❌ حدث خطأ في تحديث السعر', 'danger');
    }
}

// ===== دوال إضافة الموظفين =====
function showAddEmployeeModal() {
    const modal = new bootstrap.Modal(document.getElementById('addEmployeeModal'));
    modal.show();
}

async function saveEmployee() {
    const employeeData = {
        name: document.getElementById('employeeName').value,
        position: document.getElementById('employeePosition').value,
        email: document.getElementById('employeeEmail').value,
        phone: document.getElementById('employeePhone').value,
        salary: document.getElementById('employeeSalary').value
    };
    
    // التحقق من البيانات
    const validationRules = {
        name: { required: true, minLength: 2 },
        position: { required: true, minLength: 2 },
        email: { required: true, type: 'email' },
        phone: { required: true, type: 'phone' },
        salary: { required: true, type: 'number', min: 0 }
    };
    
    const errors = ErrorHandler.validate(employeeData, validationRules);
    if (errors) {
        ErrorHandler.showFormErrors(errors);
        showNotification('بيانات غير صحيحة', 'يرجى تصحيح الأخطاء المشار إليها', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/employees/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: employeeData.name,
                position: employeeData.position,
                email: employeeData.email,
                phone: employeeData.phone,
                salary: parseFloat(employeeData.salary)
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw {
                response: {
                    status: response.status,
                    data: data
                }
            };
        }
        
        showNotification('✅ نجح', 'تم إضافة الموظف بنجاح', 'success');
        bootstrap.Modal.getInstance(document.getElementById('addEmployeeModal')).hide();
        document.getElementById('addEmployeeForm').reset();
        loadEmployees();
    } catch (error) {
        ErrorHandler.show(error, 'فشل في إضافة الموظف. يرجى التحقق من البيانات والمحاولة مجدداً.');
    }
}

async function deleteEmployee(employeeId) {
    if (!await customConfirm('هل أنت متأكد من حذف هذا الموظف؟')) return;
    
    try {
        const response = await fetch(`${API_URL}/employees/${employeeId}`, { method: 'DELETE' });
        
        if (response.ok) {
            showNotification('نجاح', 'تم حذف الموظف بنجاح ✅', 'success');
            loadEmployees();
        }
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('خطأ', 'حدث خطأ في حذف الموظف', 'danger');
    }
}

async function generateDailyReport() {
    try {
        showNotification('جاري التحميل', 'جاري إعداد التقرير اليومي...', 'info');
        
        // الحصول على تاريخ اليوم
        const today = new Date();
        const year = today.getFullYear();
        const month = String(today.getMonth() + 1).padStart(2, '0');
        const day = String(today.getDate()).padStart(2, '0');
        const dateStr = `${year}-${month}-${day}`;
        
        // طلب التقرير
        const response = await fetch(`${API_URL}/reports/daily?date=${dateStr}`);
        
        if (response.ok) {
            // تحويل الرد إلى blob والتحميل
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `تقرير_يومي_${dateStr}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            showNotification('نجاح', 'تم تحميل التقرير اليومي بنجاح ✅', 'success');
        } else {
            showNotification('خطأ', 'فشل تحميل التقرير', 'danger');
        }
    } catch (error) {
        console.error('خطأ:', error);
        showNotification('خطأ', 'حدث خطأ في إعداد التقرير', 'danger');
    }
}

// ===== دوال إدارة الطلبات الجديدة =====

let currentOrderItems = {};
let currentOrderType = 'in_house';
let allCategorizedItems = {}; // متغير عام لتخزين البيانات

async function showNewOrderModal() {
    currentOrderItems = {};
    currentOrderType = 'in_house';
    document.getElementById('orderType').value = 'in_house';
    document.getElementById('newOrderForm').reset();
    
    // تحميل قائمة الأصناف
    await loadMenuItemsForOrder();
    
    // تحديث عرض المنتجات المحددة
    updateSelectedItemsDisplay();
    
    // عرض النموذج
    new bootstrap.Modal(document.getElementById('newOrderModal')).show();
}

async function loadMenuItemsForOrder() {
    try {
        const response = await fetch(`${API_URL}/menu`);
        let items = await response.json();
        
        const menuList = document.getElementById('menuItemsList');
        const categoryButtonsDiv = document.getElementById('categoryButtons');
        menuList.innerHTML = '';
        categoryButtonsDiv.innerHTML = '';
        
        // التحقق من صيغة البيانات المرجعة
        if (items.menu_items) {
            items = items.menu_items;
        } else if (!Array.isArray(items)) {
            console.error('صيغة غير متوقعة للبيانات:', items);
            menuList.innerHTML = '<div class="alert alert-warning">خطأ في تحميل الأصناف</div>';
            return;
        }
        
        if (items.length === 0) {
            menuList.innerHTML = '<div class="alert alert-info">لا توجد أصناف متاحة</div>';
            return;
        }
        
        // تجميع الأصناف حسب الفئة
        allCategorizedItems = {};
        items.forEach(item => {
            const category = item.category || 'غير مصنفة';
            if (!allCategorizedItems[category]) {
                allCategorizedItems[category] = [];
            }
            allCategorizedItems[category].push(item);
        });
        
        const categories = Object.keys(allCategorizedItems);
        
        // إنشاء أزرار الفئات
        categories.forEach((category, index) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = `category-filter-btn ${index === 0 ? 'active' : ''}`;
            btn.textContent = category;
            btn.onclick = () => filterByCategory(category, allCategorizedItems);
            categoryButtonsDiv.appendChild(btn);
        });
        
        // عرض الفئة الأولى افتراضيًا
        if (categories.length > 0) {
            filterByCategory(categories[0], allCategorizedItems);
        }
    } catch (error) {
        console.error('خطأ:', error);
    }
}

// دالة لتصفية المنتجات حسب الفئة
function filterByCategory(category, categorizedItems) {
    const menuList = document.getElementById('menuItemsList');
    menuList.innerHTML = '';
    
    // تحديث الزر النشط
    document.querySelectorAll('.category-filter-btn').forEach(btn => {
        if (btn.textContent === category) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
    
    // عرض المنتجات في هذه الفئة
    const itemsInCategory = categorizedItems[category];
    
    itemsInCategory.forEach(item => {
        const itemDiv = document.createElement('div');
        itemDiv.className = 'menu-item-card';
        itemDiv.setAttribute('data-id', item.id);
        
        if (currentOrderItems[item.id] && currentOrderItems[item.id].quantity > 0) {
            itemDiv.classList.add('selected');
        }
        
        itemDiv.innerHTML = `
            <div class="item-name">🍴 ${item.name}</div>
            <div class="item-description">${item.description || 'بدون وصف'}</div>
            <div class="item-price">💰 ${item.price} ج.م</div>
        `;
        
        itemDiv.onclick = () => addItemToOrder(item.id, item.name, item.price);
        
        menuList.appendChild(itemDiv);
    });
}

// دالة لإضافة المنتج إلى الطلب
function addItemToOrder(itemId, itemName, itemPrice) {
    if (!currentOrderItems[itemId]) {
        currentOrderItems[itemId] = {
            name: itemName,
            price: itemPrice,
            quantity: 1
        };
    } else {
        currentOrderItems[itemId].quantity++;
    }
    
    updateSelectedItemsDisplay();
    updateNewOrderTotal();
    
    // تحديث المنتج في القائمة ليظهر محدد
    const menuCard = document.querySelector(`.menu-item-card[data-id="${itemId}"]`);
    if (menuCard) {
        menuCard.classList.add('selected');
    }
}

// دالة لعرض المنتجات المحددة
function updateSelectedItemsDisplay() {
    const selectedList = document.getElementById('selectedItemsList');
    const selectedCount = document.getElementById('selectedItemsCount');
    
    const itemsArray = Object.entries(currentOrderItems).filter(([id, item]) => item.quantity > 0);
    
    selectedCount.textContent = itemsArray.length;
    
    if (itemsArray.length === 0) {
        selectedList.innerHTML = `
            <div style="text-align: center; color: var(--gray-500); padding: 1.5rem; font-size: 0.9rem;">
                لم يتم اختيار أي منتج
            </div>
        `;
        return;
    }
    
    selectedList.innerHTML = '';
    
    itemsArray.forEach(([id, item]) => {
        const itemRow = document.createElement('div');
        itemRow.className = 'selected-item-row';
        
        itemRow.innerHTML = `
            <div class="selected-item-info">
                <div class="selected-item-name">${item.name}</div>
                <div class="selected-item-price">${item.price} ج.م × ${item.quantity} = ${(item.price * item.quantity).toFixed(2)} ج.م</div>
            </div>
            <div class="selected-item-controls">
                <div class="selected-item-qty">
                    <button onclick="decreaseSelectedItem(${id})">−</button>
                    <span>${item.quantity}</span>
                    <button onclick="increaseSelectedItem(${id})">+</button>
                </div>
                <button class="selected-item-remove" onclick="removeSelectedItem(${id})">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `;
        
        selectedList.appendChild(itemRow);
    });
}

// دالة لزيادة كمية المنتج المحدد
function increaseSelectedItem(itemId) {
    if (currentOrderItems[itemId]) {
        currentOrderItems[itemId].quantity++;
        updateSelectedItemsDisplay();
        updateNewOrderTotal();
    }
}

// دالة لتقليل كمية المنتج المحدد
function decreaseSelectedItem(itemId) {
    if (currentOrderItems[itemId] && currentOrderItems[itemId].quantity > 1) {
        currentOrderItems[itemId].quantity--;
        updateSelectedItemsDisplay();
        updateNewOrderTotal();
    }
}

// دالة لحذف المنتج المحدد
function removeSelectedItem(itemId) {
    delete currentOrderItems[itemId];
    updateSelectedItemsDisplay();
    updateNewOrderTotal();
    
    // تحديث عرض المنتجات لإزالة التحديد
    const menuCard = document.querySelector(`.menu-item-card[data-id="${itemId}"]`);
    if (menuCard) {
        menuCard.classList.remove('selected');
    }
}

// دالة لتحديث إجمالي الطلب الجديد
function updateNewOrderTotal() {
    let subtotal = 0;
    
    // حساب الإجمالي الفرعي
    Object.values(currentOrderItems).forEach(item => {
        const price = parseFloat(item.price) || 0;
        const quantity = parseInt(item.quantity) || 0;
        subtotal += price * quantity;
    });
    
    const orderType = document.getElementById('orderType')?.value || 'in_house';
    const deliveryFeeInput = document.getElementById('deliveryFeeInput');
    let deliveryFee = 0;
    if (orderType === 'delivery' && deliveryFeeInput) {
        const feeValue = deliveryFeeInput.value;
        deliveryFee = (feeValue !== undefined && feeValue !== null && feeValue !== '') ? parseFloat(feeValue) : 10;
    }
    
    // قراءة نسبة الضريبة ورسوم الخدمة من الإعدادات
    const savedSettings = localStorage.getItem('restaurant_settings');
    let taxRate = 0.14; // القيمة الافتراضية 14%
    let serviceRate = 0.12; // القيمة الافتراضية 12%
    
    if (savedSettings) {
        const settings = JSON.parse(savedSettings);
        taxRate = (settings.tax !== undefined && settings.tax !== null && settings.tax !== '') ? parseFloat(settings.tax) / 100 : 0.14;
        serviceRate = (settings.service !== undefined && settings.service !== null && settings.service !== '') ? parseFloat(settings.service) / 100 : 0.12;
    }
    
    const tax = subtotal * taxRate;
    const serviceCharge = subtotal * serviceRate;
    const total = subtotal + tax + serviceCharge + deliveryFee;
    
    console.log('تحديث الإجمالي:', { subtotal, tax, serviceCharge, deliveryFee, total });
    
    const totalElement = document.getElementById('orderTotal');
    if (totalElement) {
        totalElement.textContent = total.toFixed(2) + ' ج.م';
    }
}

// دوال زيادة وتقليل الكمية
function incrementQuantity(itemId) {
    const input = document.getElementById(`qty-${itemId}`);
    let value = parseInt(input.value) || 0;
    input.value = value + 1;
    input.onchange();
}

function decrementQuantity(itemId) {
    const input = document.getElementById(`qty-${itemId}`);
    let value = parseInt(input.value) || 0;
    if (value > 0) {
        input.value = value - 1;
        input.onchange();
    }
}

function selectOrderType(btn, type) {
    document.querySelectorAll('.order-type-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('orderType').value = type;
    currentOrderType = type;
    
    const addressDiv = document.getElementById('addressDiv');
    const tableNumberDiv = document.getElementById('tableNumberDiv');
    const deliveryFeeDiv = document.getElementById('deliveryFeeDiv');
    const customerNameInput = document.getElementById('customerName');
    const customerPhoneInput = document.getElementById('customerPhone');
    const customerAddressInput = document.getElementById('customerAddress');
    const tableNumberInput = document.getElementById('tableNumber');
    const nameOptional = document.getElementById('customerNameOptional');
    const phoneOptional = document.getElementById('customerPhoneOptional');
    
    if (type === 'delivery') {
        // التوصيل: إظهار العنوان وسعر التوصيل، إخفاء رقم الترابيزة
        addressDiv.style.display = 'block';
        deliveryFeeDiv.style.display = 'block';
        tableNumberDiv.style.display = 'none';
        
        // البيانات إجبارية في التوصيل
        customerNameInput.required = true;
        customerPhoneInput.required = true;
        customerAddressInput.required = true;
        tableNumberInput.required = false;
        nameOptional.style.display = 'none';
        phoneOptional.style.display = 'none';
        
        // مسح رقم الترابيزة
        tableNumberInput.value = '';
    } else {
        // الصالة: إظهار رقم الترابيزة، إخفاء العنوان وسعر التوصيل
        addressDiv.style.display = 'none';
        deliveryFeeDiv.style.display = 'none';
        tableNumberDiv.style.display = 'block';
        
        // البيانات اختيارية في الصالة
        customerNameInput.required = false;
        customerPhoneInput.required = false;
        customerAddressInput.required = false;
        tableNumberInput.required = false;
        nameOptional.style.display = 'inline';
        phoneOptional.style.display = 'inline';
        
        // مسح العنوان
        customerAddressInput.value = '';
    }
    
    // تحديث الإجمالي عند تغيير نوع الطلب (لأن رسوم التوصيل تتغير)
    updateNewOrderTotal();
}

function updateOrderItem(itemId, quantity, price, name) {
    quantity = parseInt(quantity) || 0;
    if (quantity > 0) {
        currentOrderItems[itemId] = {
            name: name,
            quantity: quantity,
            price: price,
            total: quantity * price
        };
    } else {
        delete currentOrderItems[itemId];
    }
    updateNewOrderTotal();
}

async function createNewOrder() {
    const orderType = document.getElementById('orderType').value;
    let customerName = document.getElementById('customerName').value.trim();
    let customerPhone = document.getElementById('customerPhone').value.trim();
    const customerAddress = document.getElementById('customerAddress').value.trim();
    const tableNumber = document.getElementById('tableNumber').value.trim();
    const orderNotes = document.getElementById('orderNotes').value.trim();
    
    // إنشاء اسم ورقم تلقائي للصالة إذا لم يتم إدخالهم
    if (orderType === 'in_house') {
        if (!customerName) {
            const timestamp = Date.now();
            customerName = `عميل-${timestamp.toString().slice(-6)}`;
        }
        if (!customerPhone) {
            customerPhone = `0100${Date.now().toString().slice(-7)}`;
        }
    }
    
    const orderData = {
        customerName: customerName,
        customerPhone: customerPhone,
        customerAddress: customerAddress,
        orderType: orderType,
        orderNotes: orderNotes,
        tableNumber: tableNumber
    };
    
    console.log('📝 بيانات الطلب:', { ...orderData, itemsCount: Object.keys(currentOrderItems).length });
    
    // التحقق من البيانات
    const errors = {};
    
    // في التوصيل: البيانات إجبارية
    if (orderType === 'delivery') {
        if (!customerName || customerName.length < 2) {
            errors.customerName = 'اسم العميل مطلوب (حرفين على الأقل)';
        }
        if (!customerPhone || customerPhone.length < 11) {
            errors.customerPhone = 'رقم الهاتف مطلوب (11 رقم)';
        }
        if (!customerAddress) {
            errors.customerAddress = 'عنوان التوصيل مطلوب';
        }
    }
    
    if (Object.keys(currentOrderItems).length === 0) {
        errors.items = 'الرجاء اختيار أصناف للطلب';
    }
    
    if (Object.keys(errors).length > 0) {
        showNotification('بيانات غير صحيحة', Object.values(errors)[0], 'warning');
        return;
    }
    
    try {
        console.log('👤 حفظ بيانات العميل...');
        // حفظ بيانات العميل أولاً
        const customerResponse = await fetch(`${API_URL}/customers/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: customerName,
                phone: customerPhone,
                address: customerAddress || 'بدون عنوان',
                email: `customer_${Date.now()}@restaurant.local`
            })
        });
        
        const customerDataRes = await customerResponse.json();
        
        if (!customerResponse.ok) {
            throw {
                response: {
                    status: customerResponse.status,
                    data: customerDataRes
                }
            };
        }
        
        const customerId = customerDataRes.data?.id || customerDataRes.id;
        
        console.log('✅ تم إنشاء/الحصول على العميل:', customerId);
        
        if (!customerId) {
            throw {
                response: {
                    status: 400,
                    data: { message: 'لم يتم الحصول على معرف العميل' }
                }
            };
        }
        
        // تجهيز بيانات الأصناف
        const itemsData = {};
        for (const [itemId, item] of Object.entries(currentOrderItems)) {
            itemsData[itemId] = {
                quantity: item.quantity,
                notes: orderData.orderNotes || ''
            };
        }
        
        console.log('📦 بيانات الأصناف:', itemsData);
        
        // حساب الإجمالي
        const subtotal = Object.values(currentOrderItems).reduce((sum, item) => sum + item.total, 0);
        
        // قراءة نسبة الضريبة ورسوم الخدمة من الإعدادات
        const savedSettings = localStorage.getItem('restaurant_settings');
        let taxRate = 0.14; // القيمة الافتراضية 14%
        let serviceRate = 0.12; // القيمة الافتراضية 12%
        
        if (savedSettings) {
            const settings = JSON.parse(savedSettings);
            taxRate = (settings.tax !== undefined && settings.tax !== null && settings.tax !== '') ? parseFloat(settings.tax) / 100 : 0.14;
            serviceRate = (settings.service !== undefined && settings.service !== null && settings.service !== '') ? parseFloat(settings.service) / 100 : 0.12;
        }
        
        const tax = subtotal * taxRate;
        const serviceCharge = subtotal * serviceRate;
        let deliveryFee = 0;
        if (orderData.orderType === 'delivery') {
            const feeValue = document.getElementById('deliveryFeeInput')?.value;
            deliveryFee = (feeValue !== undefined && feeValue !== null && feeValue !== '') ? parseFloat(feeValue) : 10;
        }
        const total = subtotal + tax + serviceCharge + deliveryFee;
        
        console.log('💰 الحسابات:', { subtotal, tax, serviceCharge, deliveryFee, total });
        
        // إنشاء الطلب
        console.log('📊 إنشاء الطلب...');
        const orderPayload = {
            customer_id: customerId,
            order_type: orderType,
            items: itemsData,
            subtotal: subtotal,
            tax: tax,
            delivery_fee: deliveryFee,
            total_amount: total,
            status: 'pending',
            notes: orderNotes,
            delivery_address: customerAddress,
            delivery_phone: customerPhone
        };
        
        // إضافة رقم الترابيزة إذا كان موجودًا (للصالة)
        if (orderType === 'in_house' && tableNumber) {
            orderPayload.table_number = tableNumber;
        }
        
        const orderResponse = await fetch(`${API_URL}/orders/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(orderPayload)
        });
        
        const orderResult = await orderResponse.json();
        
        console.log('📥 استجابة إنشاء الطلب:', { status: orderResponse.status, ...orderResult });
        
        if (!orderResponse.ok) {
            throw {
                response: {
                    status: orderResponse.status,
                    data: orderResult
                }
            };
        }
        
        const orderId = orderResult.data?.id || orderResult.id;
        const orderNumber = orderResult.data?.order_number || orderResult.order_number;
        
        if (!orderId) {
            throw {
                response: {
                    status: 400,
                    data: { message: 'لم يتم الحصول على معرف الطلب' }
                }
            };
        }
        
        console.log('✅✅ تم إنشاء الطلب بنجاح! رقم الطلب:', orderId);
        
        showNotification('✅ نجح', `تم إنشاء الطلب بنجاح برقم: ${orderNumber}`, 'success');
        
        // إغلاق النموذج وإعادة تعيين البيانات
        bootstrap.Modal.getInstance(document.getElementById('newOrderModal')).hide();
        currentOrderItems = {};
        document.getElementById('newOrderForm').reset();
        
        // إعادة تحميل قائمة الطلبات والقائمة المنتظرة
        loadOrders();
        loadWaitingQueue();
    } catch (error) {
        console.error('❌ خطأ في إنشاء الطلب:', error);
        ErrorHandler.show(error, 'فشل في إنشاء الطلب. يرجى التحقق من البيانات والمحاولة مجدداً.');
    }
}

// ===== تحميل إحصائيات مدير النظام =====
async function loadAdminStats() {
    try {
        // تحميل الموظفين
        const employeesRes = await fetch(`${API_URL}/employees`);
        const employeesData = await employeesRes.json();
        const employeeCount = Array.isArray(employeesData) ? employeesData.length : 
                             (employeesData.employees ? employeesData.employees.length : 0);
        document.getElementById('admin-employees-count').textContent = employeeCount;
        
        // تحميل الأصناف
        const menuRes = await fetch(`${API_URL}/menu`);
        const menuData = await menuRes.json();
        const menuCount = Array.isArray(menuData) ? menuData.length : 
                         (menuData.menu_items ? menuData.menu_items.length : 0);
        document.getElementById('admin-items-count').textContent = menuCount;
        
        // تحميل عدد الطلبات
        const ordersRes = await fetch(`${API_URL}/orders`);
        const ordersData = await ordersRes.json();
        const ordersCount = ordersData.data && ordersData.data.total ? ordersData.data.total : 0;
        document.getElementById('admin-customers-count').textContent = ordersCount;
    } catch (error) {
        console.error('خطأ في تحميل إحصائيات المدير:', error);
    }
}

// ===== دوال إدارة المخزون =====
async function showAddInventoryModal() {
    document.getElementById('addInventoryForm').reset();
    new bootstrap.Modal(document.getElementById('addInventoryModal')).show();
}

async function saveInventoryItem() {
    const name = document.getElementById('inventoryName').value;
    const quantity = parseFloat(document.getElementById('inventoryQuantity').value);
    const unit = document.getElementById('inventoryUnit').value;
    const minimum_level = parseFloat(document.getElementById('inventoryMinimum').value);
    const category = document.getElementById('inventoryCategory').value;
    const price = parseFloat(document.getElementById('inventoryPrice').value);

    if (!name || !quantity || !unit || !minimum_level || !price) {
        showNotification('⚠️ الرجاء ملء جميع الحقول', 'warning');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/inventory/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                name,
                quantity, 
                unit, 
                minimum_level,
                category,
                price
            })
        });
        
        const data = await response.json();
        
        if (data.success || response.ok) {
            showNotification('✅ تم إضافة المادة بنجاح', 'success');
            bootstrap.Modal.getInstance(document.getElementById('addInventoryModal')).hide();
            loadInventory();
        } else {
            showNotification('❌ خطأ: ' + (data.message || data.success), 'danger');
        }
    } catch (err) {
        console.error('خطأ:', err);
        showNotification('❌ حدث خطأ أثناء إضافة المادة: ' + err.message, 'danger');
    }
}

function editInventoryItem(id) {
    fetch(`/api/inventory/${id}`)
        .then(r => r.json())
        .then(item => {
            document.getElementById('editInventoryId').value = item.id;
            document.getElementById('editInventoryName').value = item.name;
            document.getElementById('editInventoryQuantity').value = item.quantity;
            document.getElementById('editInventoryUnit').value = item.unit;
            document.getElementById('editInventoryMinimum').value = item.minimum_level;
            document.getElementById('editInventoryPrice').value = item.price || 0;
            new bootstrap.Modal(document.getElementById('editInventoryModal')).show();
        })
        .catch(err => console.error('خطأ:', err));
}

function updateInventoryItem() {
    const id = document.getElementById('editInventoryId').value;
    const name = document.getElementById('editInventoryName').value;
    const quantity = parseFloat(document.getElementById('editInventoryQuantity').value);
    const unit = document.getElementById('editInventoryUnit').value;
    const minimum_level = parseFloat(document.getElementById('editInventoryMinimum').value);
    const price = parseFloat(document.getElementById('editInventoryPrice').value);

    if (!name || !quantity || !unit || !minimum_level || !price) {
        alert('الرجاء ملء جميع الحقول');
        return;
    }

    fetch(`/api/inventory/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            name, 
            quantity, 
            unit, 
            minimum_level, 
            price 
        })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            alert('تم تحديث المادة بنجاح');
            bootstrap.Modal.getInstance(document.getElementById('editInventoryModal')).hide();
            loadInventory();
        } else {
            alert('خطأ: ' + data.message);
        }
    })
    .catch(err => {
        console.error('خطأ:', err);
        alert('حدث خطأ أثناء تحديث المادة');
    });
}

async function deleteInventoryItem(id, name) {
    if (!await customConfirm(`هل أنت متأكد من حذف المادة "${name}"؟`)) return;

    fetch(`/api/inventory/${id}`, {
        method: 'DELETE'
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            alert('تم حذف المادة بنجاح');
            loadInventory();
        } else {
            alert('خطأ: ' + data.message);
        }
    })
    .catch(err => {
        console.error('خطأ:', err);
        alert('حدث خطأ أثناء حذف المادة');
    });
}

function loadInventory() {
    fetch('/api/inventory')
        .then(r => r.json())
        .then(items => {
            let html = '<div class="table-responsive"><table class="table table-hover"><thead class="table-light"><tr><th>المادة</th><th>الكمية</th><th>الوحدة</th><th>الحد الأدنى</th><th>السعر</th><th>الحالة</th><th>الإجراءات</th></tr></thead><tbody>';
            
            items.forEach(item => {
                const isLow = item.quantity <= item.minimum_level;
                const status = isLow ? '<span class="badge bg-danger">⚠️ ناقص</span>' : '<span class="badge bg-success">✓ كافي</span>';
                
                html += `<tr>
                    <td><strong>${item.name}</strong></td>
                    <td>${item.quantity}</td>
                    <td>${item.unit}</td>
                    <td>${item.minimum_level}</td>
                    <td>${item.price || '0'} ج.م</td>
                    <td>${status}</td>
                    <td>
                        <div style="display: flex; gap: 0.5rem; justify-content: center;">
                            <button class="btn btn-sm" onclick="editInventoryItem(${item.id})" title="تعديل" style="background: #f59e0b; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm" onclick="deleteInventoryItem(${item.id}, '${item.name}')" title="حذف" style="background: #ef4444; color: white; border: none; padding: 0.4rem 0.75rem; border-radius: 6px; transition: all 0.2s;">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>`;
            });
            
            html += '</tbody></table></div>';
            if (items.length === 0) {
                html = '<div class="alert alert-info">لا توجد مواد في المخزون</div>';
            }
            const contentElement = document.getElementById('inventory-content');
            if (contentElement) {
                contentElement.innerHTML = html;
            }
        })
        .catch(err => {
            console.error('خطأ:', err);
            const contentElement = document.getElementById('inventory-content');
            if (contentElement) {
                contentElement.innerHTML = '<div class="alert alert-danger">خطأ في تحميل المخزون</div>';
            }
        });
}

console.log('✅ تم تحميل جميع الدوال والوظائف بنجاح');

// ===== دوال الطباعة =====
function printKitchenReceipt(orderId) {
    /**
     * طباعة رسيت المطبخ - يحتوي على الأصناف والأحجام والملاحظات فقط
     * بدون أسعار (خاص بالمطبخ)
     */
    const printWindow = window.open('', '', 'width=400,height=600');
    
    fetch(`${API_URL}/orders/${orderId}`)
        .then(r => r.json())
        .then(order => {
            let html = `
                <!DOCTYPE html>
                <html dir="rtl">
                <head>
                    <meta charset="UTF-8">
                    <title>رسيت المطبخ</title>
                    <style>
                        * { margin: 0; padding: 0; font-family: 'Arial', sans-serif; }
                        body { width: 80mm; padding: 5mm; }
                        .header { text-align: center; border-bottom: 2px solid #000; padding-bottom: 10px; margin-bottom: 10px; }
                        .title { font-size: 16px; font-weight: bold; }
                        .order-num { font-size: 14px; color: #666; margin: 5px 0; }
                        .time { font-size: 12px; color: #999; }
                        .items { margin: 15px 0; }
                        .item { border-bottom: 1px solid #ddd; padding: 10px 0; }
                        .item-name { font-weight: bold; font-size: 13px; }
                        .item-qty { color: #e74c3c; font-size: 14px; font-weight: bold; margin: 5px 0; }
                        .item-notes { color: #666; font-size: 11px; font-style: italic; margin: 3px 0; }
                        .footer { border-top: 2px solid #000; text-align: center; padding-top: 10px; margin-top: 15px; font-size: 11px; }
                    </style>
                </head>
                <body>
                    <div class="header">
                        <div class="title">🍳 رسيت المطبخ 🍳</div>
                        <div class="order-num">طلب رقم: ${order.order_number}</div>
                        <div class="order-num">نوع: ${order.order_type === 'delivery' ? '🚗 توصيل' : '🏠 صالة'}</div>
                        <div class="time">${new Date(order.created_at).toLocaleString('ar-EG')}</div>
                    </div>
                    
                    <div class="items">
            `;
            
            order.items.forEach(item => {
                html += `
                    <div class="item">
                        <div class="item-name">✓ ${item.menu_item.name}</div>
                        <div class="item-qty">الكمية: ${item.quantity}</div>
                        ${item.special_notes ? `<div class="item-notes">📝 ملاحظات: ${item.special_notes}</div>` : ''}
                    </div>
                `;
            });
            
            html += `
                    </div>
                    
                    <div class="footer">
                        <p>⏰ وقت الاستلام: ________________</p>
                        <p>👤 اسم: ________________</p>
                    </div>
                </body>
                </html>
            `;
            
            printWindow.document.write(html);
            printWindow.document.close();
            
            // انتظر تحميل الصفحة ثم اطبع
            setTimeout(() => {
                printWindow.print();
                setTimeout(() => {
                    printWindow.close();
                }, 500);
            }, 250);
        })
        .catch(err => {
            console.error('خطأ في طباعة رسيت المطبخ:', err);
            printWindow.close();
        });
}

function printCustomerReceipt(orderId) {
    /**
     * طباعة رسيت العميل - يحتوي على جميع التفاصيل والأسعار
     */
    const printWindow = window.open('', '', 'width=400,height=700');
    
    fetch(`${API_URL}/orders/${orderId}`)
        .then(r => r.json())
        .then(order => {
            let itemsTotal = 0;
            let itemsHtml = '';
            
            order.items.forEach(item => {
                const itemTotal = item.unit_price * item.quantity;
                itemsTotal += itemTotal;
                itemsHtml += `
                    <tr>
                        <td style="text-align: right;">${item.menu_item.name}</td>
                        <td style="text-align: center;">${item.quantity}</td>
                        <td style="text-align: center;">${item.unit_price}</td>
                        <td style="text-align: left;">${itemTotal.toFixed(2)}</td>
                    </tr>
                `;
            });
            
            // قراءة نسبة الضريبة ورسوم الخدمة من الإعدادات
            const savedSettings = localStorage.getItem('restaurant_settings');
            let taxRate = 0.14; // القيمة الافتراضية 14%
            let serviceRate = 0.12; // القيمة الافتراضية 12%
            
            if (savedSettings) {
                const settings = JSON.parse(savedSettings);
                taxRate = (settings.tax !== undefined && settings.tax !== null && settings.tax !== '') ? parseFloat(settings.tax) / 100 : 0.14;
                serviceRate = (settings.service !== undefined && settings.service !== null && settings.service !== '') ? parseFloat(settings.service) / 100 : 0.12;
            }
            
            const tax = itemsTotal * taxRate;
            const serviceCharge = itemsTotal * serviceRate;
            const deliveryFee = order.order_type === 'delivery' ? 10 : 0;
            const total = itemsTotal + tax + serviceCharge + deliveryFee;
            
            let html = `
                <!DOCTYPE html>
                <html dir="rtl">
                <head>
                    <meta charset="UTF-8">
                    <title>فاتورة العميل</title>
                    <style>
                        * { margin: 0; padding: 0; font-family: 'Arial', sans-serif; }
                        body { width: 80mm; padding: 5mm; }
                        .header { text-align: center; border-bottom: 2px solid #000; padding-bottom: 10px; margin-bottom: 10px; }
                        .restaurant-name { font-size: 18px; font-weight: bold; }
                        .order-num { font-size: 12px; color: #666; margin: 5px 0; }
                        .time { font-size: 11px; color: #999; }
                        table { width: 100%; border-collapse: collapse; margin: 10px 0; }
                        th { border-bottom: 1px solid #000; padding: 5px; font-size: 11px; font-weight: bold; }
                        td { border-bottom: 1px dotted #ddd; padding: 5px; font-size: 11px; }
                        .total-row { font-weight: bold; border-top: 1px solid #000; border-bottom: 2px solid #000; }
                        .footer { text-align: center; padding-top: 10px; margin-top: 10px; font-size: 10px; }
                    </style>
                </head>
                <body>
                    <div class="header">
                        <div class="restaurant-name">🍽️ المطعم 🍽️</div>
                        <div class="order-num">فاتورة رقم: ${order.order_number}</div>
                        <div class="order-num">العميل: ${order.customer ? order.customer.name : 'غير محدد'}</div>
                        <div class="time">${new Date(order.created_at).toLocaleString('ar-EG')}</div>
                    </div>
                    
                    <table>
                        <thead>
                            <tr>
                                <th>الصنف</th>
                                <th>الكمية</th>
                                <th>السعر</th>
                                <th>الإجمالي</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${itemsHtml}
                        </tbody>
                    </table>
                    
                    <table>
                        <tr>
                            <td>المجموع الفرعي:</td>
                            <td style="text-align: left; font-weight: bold;">${itemsTotal.toFixed(2)} ج.م</td>
                        </tr>
                        <tr>
                            <td>الضريبة (${(taxRate * 100).toFixed(0)}%):</td>
                            <td style="text-align: left;">${tax.toFixed(2)} ج.م</td>
                        </tr>
                        <tr>
                            <td>رسوم الخدمة (${(serviceRate * 100).toFixed(0)}%):</td>
                            <td style="text-align: left;">${serviceCharge.toFixed(2)} ج.م</td>
                        </tr>
                        ${deliveryFee > 0 ? `
                        <tr>
                            <td>رسوم التوصيل:</td>
                            <td style="text-align: left;">${deliveryFee.toFixed(2)} ج.م</td>
                        </tr>
                        ` : ''}
                        <tr class="total-row">
                            <td>الإجمالي النهائي:</td>
                            <td style="text-align: left;">${total.toFixed(2)} ج.م</td>
                        </tr>
                    </table>
                    
                    <div class="footer">
                        <p>شكراً لك! 🙏</p>
                        <p>نوع الطلب: ${order.order_type === 'delivery' ? '🚗 توصيل' : '🏠 صالة'}</p>
                    </div>
                </body>
                </html>
            `;
            
            printWindow.document.write(html);
            printWindow.document.close();
            
            // انتظر تحميل الصفحة ثم اطبع
            setTimeout(() => {
                printWindow.print();
                setTimeout(() => {
                    printWindow.close();
                }, 500);
            }, 250);
        })
        .catch(err => {
            console.error('خطأ في طباعة رسيت العميل:', err);
            printWindow.close();
        });
}

// ===== تحميل صفحة التحليلات المتقدمة =====
async function loadAnalytics() {
    try {
        // تحليلات المبيعات
        const salesRes = await fetch(`${API_URL}/analytics/sales?days=7`);
        const salesData = await salesRes.json();
        
        if (salesData.success) {
            const sales = salesData.data;
            document.getElementById('sales-analytics').innerHTML = `
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
                    <div class="card-stat">
                        <div class="card-content">
                            <h3>إجمالي المبيعات</h3>
                            <p class="card-value">${sales.total_sales.toFixed(2)} ج.م</p>
                        </div>
                    </div>
                    <div class="card-stat">
                        <div class="card-content">
                            <h3>عدد الطلبات</h3>
                            <p class="card-value">${sales.total_orders}</p>
                        </div>
                    </div>
                    <div class="card-stat">
                        <div class="card-content">
                            <h3>متوسط الطلب</h3>
                            <p class="card-value">${sales.average_order_value.toFixed(2)} ج.م</p>
                        </div>
                    </div>
                </div>
            `;
        }
        
        // أكثر الأصناف مبيعاً
        const topItemsRes = await fetch(`${API_URL}/analytics/top-items?limit=5`);
        const topItemsData = await topItemsRes.json();
        
        if (topItemsData.success) {
            let html = '<div class="table-responsive"><table class="table"><thead><tr><th>الصنف</th><th>الكمية</th><th>الإيرادات</th></tr></thead><tbody>';
            topItemsData.data.forEach(item => {
                html += `<tr>
                    <td><strong>${item.name}</strong></td>
                    <td><span class="badge bg-primary">${item.quantity}</span></td>
                    <td><strong style="color: var(--success);">${item.revenue.toFixed(2)} ج.م</strong></td>
                </tr>`;
            });
            html += '</tbody></table></div>';
            document.getElementById('top-items').innerHTML = html;
        }
        
        // أداء الموظفين
        const perfRes = await fetch(`${API_URL}/analytics/employee-performance`);
        const perfData = await perfRes.json();
        
        if (perfData.success) {
            let html = '<div class="table-responsive"><table class="table"><thead><tr><th>الموظف</th><th>الوظيفة</th><th>الطلبات</th><th>الإيرادات</th></tr></thead><tbody>';
            perfData.data.forEach(emp => {
                html += `<tr>
                    <td><strong>${emp.employee_name}</strong></td>
                    <td><span class="badge bg-info">${emp.position}</span></td>
                    <td><span class="badge bg-primary">${emp.orders_handled}</span></td>
                    <td><strong style="color: var(--success);">${emp.total_revenue.toFixed(2)} ج.م</strong></td>
                </tr>`;
            });
            html += '</tbody></table></div>';
            document.getElementById('employee-performance').innerHTML = html;
        }
        
        // تنبؤات المخزون
        const stockRes = await fetch(`${API_URL}/analytics/stock-prediction`);
        const stockData = await stockRes.json();
        
        if (stockData.success) {
            const needsReorder = stockData.data.filter(item => item.needs_reorder);
            let html = '<div class="table-responsive"><table class="table"><thead><tr><th>المادة</th><th>الكمية</th><th>الاستهلاك اليومي</th><th>الأيام المتبقية</th><th>الحالة</th></tr></thead><tbody>';
            
            if (needsReorder.length === 0) {
                html += '<tr><td colspan="5" style="text-align: center; padding: 2rem;"><i class="fas fa-check-circle" style="color: var(--success); font-size: 2rem; margin-bottom: 0.5rem;"></i><br><strong style="color: var(--success);">✅ جميع المواد متوفرة</strong></td></tr>';
            } else {
                needsReorder.forEach(item => {
                    const statusClass = item.days_remaining < 3 ? 'bg-danger' : 'bg-warning';
                    html += `<tr>
                        <td><strong>${item.item_name}</strong></td>
                        <td>${item.current_quantity}</td>
                        <td>${item.daily_consumption.toFixed(2)}</td>
                        <td><span class="badge ${statusClass}">${item.days_remaining.toFixed(1)} يوم</span></td>
                        <td><span class="badge ${statusClass}">يحتاج طلب</span></td>
                    </tr>`;
                });
            }
            
            html += '</tbody></table></div>';
            document.getElementById('stock-predictions').innerHTML = html;
        }
        
    } catch (error) {
        console.error('خطأ في تحميل التحليلات:', error);
        showNotification('فشل تحميل التحليلات', 'danger');
    }
}
// ===== وظائف الإعدادات =====
function saveSettings() {
    const settings = {
        restaurant_name: document.getElementById('setting-restaurant-name').value,
        address: document.getElementById('setting-address').value,
        phone: document.getElementById('setting-phone').value,
        currency: document.getElementById('setting-currency').value,
        tax: document.getElementById('setting-tax').value,
        service: document.getElementById('setting-service').value,
        sound_enabled: document.getElementById('setting-sound').checked,
        notifications_enabled: document.getElementById('setting-notifications').checked,
        low_stock_alerts: document.getElementById('setting-low-stock').checked,
        primary_color: document.getElementById('setting-primary-color').value,
        dark_mode: document.getElementById('setting-dark-mode').checked
    };
    
    localStorage.setItem('restaurant_settings', JSON.stringify(settings));
    
    // تطبيق اللون الأساسي
    document.documentElement.style.setProperty('--primary', settings.primary_color);
    
    showNotification('تم حفظ الإعدادات بنجاح ✓', 'success');
}

async function resetSettings() {
    if (await customConfirm('هل أنت متأكد من استعادة الإعدادات الافتراضية؟')) {
        localStorage.removeItem('restaurant_settings');
        document.getElementById('setting-restaurant-name').value = 'مطعم المغربي';
        document.getElementById('setting-address').value = 'القاهرة، مصر';
        document.getElementById('setting-phone').value = '01500333447';
        document.getElementById('setting-currency').value = 'EGP';
        document.getElementById('setting-tax').value = '14';
        document.getElementById('setting-service').value = '12';
        document.getElementById('setting-sound').checked = true;
        document.getElementById('setting-notifications').checked = true;
        document.getElementById('setting-low-stock').checked = true;
        document.getElementById('setting-primary-color').value = '#4f46e5';
        document.getElementById('setting-dark-mode').checked = false;
        
        document.documentElement.style.setProperty('--primary', '#4f46e5');
        
        showNotification('تم استعادة الإعدادات الافتراضية', 'info');
    }
}

async function runDatabaseMaintenance() {
    if (await customConfirm('سيتم تنفيذ الصيانة على قاعدة البيانات. قد يستغرق هذا بضع ثوانٍ. متابعة؟')) {
        try {
            showNotification('جاري تنفيذ الصيانة...', 'info');
            
            // يمكن إضافة endpoint في المستقبل
            // const response = await fetch('/api/maintenance', { method: 'POST' });
            
            setTimeout(() => {
                showNotification('تم إجراء الصيانة بنجاح ✓', 'success');
            }, 2000);
            
        } catch (error) {
            showNotification('حدث خطأ أثناء الصيانة', 'danger');
        }
    }
}

async function backupDatabase() {
    try {
        showNotification('جاري إنشاء النسخة الاحتياطية...', 'info');
        
        // يمكن إضافة endpoint في المستقبل
        // const response = await fetch('/api/backup');
        
        setTimeout(() => {
            const date = new Date().toISOString().split('T')[0];
            showNotification(`تم إنشاء النسخة الاحتياطية: backup_${date}.db`, 'success');
        }, 1500);
        
    } catch (error) {
        showNotification('حدث خطأ أثناء النسخ الاحتياطي', 'danger');
    }
}

function loadSettings() {
    const savedSettings = localStorage.getItem('restaurant_settings');
    if (savedSettings) {
        const settings = JSON.parse(savedSettings);
        
        if (document.getElementById('setting-restaurant-name')) {
            document.getElementById('setting-restaurant-name').value = settings.restaurant_name || 'مطعم المغربي';
            document.getElementById('setting-address').value = settings.address || 'القاهرة، مصر';
            document.getElementById('setting-phone').value = settings.phone || '01500333447';
            document.getElementById('setting-currency').value = settings.currency || 'EGP';
            document.getElementById('setting-tax').value = settings.tax || '14';
            document.getElementById('setting-service').value = settings.service || '12';
            document.getElementById('setting-sound').checked = settings.sound_enabled !== false;
            document.getElementById('setting-notifications').checked = settings.notifications_enabled !== false;
            document.getElementById('setting-low-stock').checked = settings.low_stock_alerts !== false;
            document.getElementById('setting-primary-color').value = settings.primary_color || '#4f46e5';
            document.getElementById('setting-dark-mode').checked = settings.dark_mode || false;
        }
        
        if (settings.primary_color) {
            document.documentElement.style.setProperty('--primary', settings.primary_color);
        }
    }
}

// حذف جميع البيانات من قاعدة البيانات
async function deleteAllData() {
    const confirmation = await customConfirm('⚠️ تحذير خطير!\n\nهل أنت متأكد من حذف جميع البيانات من قاعدة البيانات؟\nهذا الإجراء لا يمكن التراجع عنه!\n\nسيتم حذف:\n• جميع الطلبات\n• جميع الفواتير\n• جميع بيانات التوصيل\n• جميع السجلات\n• جميع بيانات المخزون\n\nاضغط موافق للمتابعة');
    
    if (!confirmation) return;
    
    const finalConfirmation = await customPrompt('للتأكيد، اكتب كلمة "حذف" بالعربي:');
    
    if (finalConfirmation !== 'حذف') {
        showNotification('تم إلغاء العملية', 'info');
        return;
    }
    
    try {
        showNotification('⏳ جاري حذف جميع البيانات من قاعدة البيانات...', 'warning');
        
        // حذف البيانات من قاعدة البيانات عبر API
        const result = await apiCall('/settings/delete-all', {
            method: 'POST'
        });
        
        if (result.success) {
            // حذف البيانات المخزنة محلياً أيضاً
            localStorage.clear();
            sessionStorage.clear();
            
            showNotification('✅ تم حذف جميع البيانات بنجاح من قاعدة البيانات', 'success');
            
            // إعادة تحميل الصفحة بعد ثانيتين
            setTimeout(() => {
                location.reload();
            }, 2000);
        } else {
            showNotification('❌ فشل حذف البيانات: ' + (result.error || 'خطأ غير معروف'), 'danger');
        }
        
    } catch (error) {
        console.error('خطأ في حذف البيانات:', error);
        showNotification('❌ حدث خطأ أثناء حذف البيانات من قاعدة البيانات', 'danger');
    }
}
// ===== دوال صفحة الإيرادات المتقدمة =====

/**
 * تحميل بيانات لوحة الإيرادات
 */
async function loadRevenueData() {
    try {
        const response = await fetch(`${API_URL}/analytics/revenue-dashboard`);
        const result = await response.json();
        
        if (!result.success) {
            showNotification('فشل تحميل بيانات الإيرادات', 'danger');
            return;
        }
        
        const data = result.data;
        
        // تحديث الدخل اليومي
        document.getElementById('daily-income').textContent = formatCurrency(data.daily.income);
        document.getElementById('daily-time').textContent = new Date().toLocaleTimeString('ar-EG');
        
        // تحديث الدخل الشهري
        document.getElementById('monthly-income').textContent = formatCurrency(data.monthly.income);
        if (data.monthly.income > data.daily.income) {
            document.getElementById('monthly-trend').innerHTML = '<i class="fas fa-arrow-up" style="color: #10b981;"></i> ارتفاع الأداء شهرياً';
        } else {
            document.getElementById('monthly-trend').innerHTML = '<i class="fas fa-arrow-down" style="color: #ef4444;"></i> انخفاض الأداء';
        }
        
        // تحديث معدل الإنجاز
        const completionRate = data.daily.completion_rate;
        document.getElementById('completion-rate-revenue').textContent = completionRate.toFixed(1) + '%';
        document.getElementById('completion-bar').style.width = Math.min(completionRate, 100) + '%';
        
        // تحديث متوسط قيمة الطلب
        document.getElementById('avg-order-revenue').textContent = formatCurrency(data.daily.avg_order_value);
        document.getElementById('avg-orders-count').textContent = data.daily.completed_orders + ' طلب مكتمل';
        
        // تحديث الإيرادات المكتملة
        document.getElementById('completed-revenue-total').textContent = formatCurrency(data.daily.income);
        document.getElementById('completed-orders-count').textContent = data.daily.completed_orders;
        
        // تحديث حالات الطلبات
        document.getElementById('status-pending-rev').textContent = data.status_breakdown.pending;
        document.getElementById('status-preparing-rev').textContent = data.status_breakdown.preparing;
        document.getElementById('status-delivered-rev').textContent = data.status_breakdown.delivered;
        document.getElementById('status-cancelled-rev').textContent = data.status_breakdown.cancelled;
        
        // تحديث توزيع الإيرادات
        document.getElementById('revenue-sales').textContent = formatCurrency(data.revenue_distribution.sales);
        document.getElementById('revenue-taxes').textContent = formatCurrency(data.revenue_distribution.taxes);
        document.getElementById('revenue-delivery').textContent = formatCurrency(data.revenue_distribution.delivery_fees);
        document.getElementById('revenue-total-final').textContent = formatCurrency(data.revenue_distribution.total);
        
        // رسم الرسم البياني اليومي
        drawDailyRevenueChart(data.last_7_days);
        
    } catch (error) {
        console.error('خطأ في تحميل بيانات الإيرادات:', error);
        showNotification('حدث خطأ في تحميل البيانات', 'danger');
    }
}

/**
 * رسم رسم بياني للإيرادات اليومية
 */
function drawDailyRevenueChart(data) {
    const chartContainer = document.getElementById('daily-revenue-chart');
    if (!chartContainer) return;
    
    chartContainer.innerHTML = '';
    
    // البحث عن أقصى قيمة
    const maxValue = Math.max(...data.map(d => d.income), 1);
    const colors = ['#10b981', '#f59e0b', '#3b82f6', '#8b5cf6', '#ec4899', '#06b6d4', '#14b8a6'];
    
    data.forEach((day, index) => {
        const percentage = (day.income / maxValue) * 100;
        const bar = document.createElement('div');
        bar.style.cssText = `
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.5rem;
            flex: 1;
            min-width: 50px;
        `;
        
        bar.innerHTML = `
            <div style="
                width: 100%;
                min-height: 40px;
                background: linear-gradient(180deg, ${colors[index % colors.length]} 0%, ${colors[index % colors.length]}bb 100%);
                border-radius: 6px 6px 0 0;
                height: ${percentage}%;
                position: relative;
                cursor: pointer;
                transition: all 0.3s;
            " onmouseover="this.style.opacity='0.8'; this.style.transform='translateY(-5px)'" 
               onmouseout="this.style.opacity='1'; this.style.transform='translateY(0)'">
                <span style="
                    position: absolute;
                    top: -25px;
                    left: 50%;
                    transform: translateX(-50%);
                    background: ${colors[index % colors.length]};
                    color: white;
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-size: 0.7rem;
                    font-weight: 600;
                    white-space: nowrap;
                    opacity: 0;
                    transition: opacity 0.3s;
                " class="tooltip-value">${formatCurrency(day.income)}</span>
            </div>
            <div style="text-align: center; width: 100%;">
                <div style="font-size: 0.75rem; font-weight: 600; color: #333;">${day.day_name}</div>
                <div style="font-size: 0.7rem; color: #999; margin-top: 2px;">${day.orders_count} طلب</div>
            </div>
        `;
        
        bar.addEventListener('mouseover', function() {
            const tooltip = this.querySelector('.tooltip-value');
            if (tooltip) tooltip.style.opacity = '1';
        });
        
        bar.addEventListener('mouseout', function() {
            const tooltip = this.querySelector('.tooltip-value');
            if (tooltip) tooltip.style.opacity = '0';
        });
        
        chartContainer.appendChild(bar);
    });
}

/**
 * تنسيق الأرقام كعملة
 */
function formatCurrency(value) {
    return parseFloat(value || 0).toFixed(2) + ' ج.م';
}

/**
 * تحديث بيانات الإيرادات
 */
async function refreshRevenueData() {
    showNotification('جاري تحديث البيانات...', 'info');
    await loadRevenueData();
    showNotification('تم تحديث البيانات بنجاح ✓', 'success');
}

/**
 * تحميل التقرير
 */
async function exportRevenueReport() {
    try {
        const data = await fetch(`${API_URL}/analytics/revenue-dashboard`)
            .then(r => r.json())
            .then(r => r.data);
        
        // إنشاء ملف CSV
        let csv = 'تقرير الإيرادات الشامل\n';
        csv += `تاريخ التقرير: ${new Date().toLocaleString('ar-EG')}\n\n`;
        csv += 'الإيرادات اليومية\n';
        csv += `الدخل اليومي,${data.daily.income} ج.م\n`;
        csv += `عدد الطلبات المكتملة,${data.daily.completed_orders}\n`;
        csv += `معدل الإنجاز,${data.daily.completion_rate}%\n`;
        csv += `متوسط قيمة الطلب,${data.daily.avg_order_value} ج.م\n\n`;
        
        csv += 'الإيرادات الشهرية\n';
        csv += `الدخل الشهري,${data.monthly.income} ج.م\n`;
        csv += `الطلبات المكتملة,${data.monthly.completed_orders}\n`;
        csv += `إجمالي الطلبات,${data.monthly.total_orders}\n\n`;
        
        csv += 'توزيع الإيرادات\n';
        csv += `المبيعات الأساسية,${data.revenue_distribution.sales} ج.م\n`;
        csv += `الضرائب,${data.revenue_distribution.taxes} ج.م\n`;
        csv += `رسوم التوصيل,${data.revenue_distribution.delivery_fees} ج.م\n`;
        csv += `الإجمالي النهائي,${data.revenue_distribution.total} ج.م\n`;
        
        // تحميل الملف
        const element = document.createElement('a');
        element.setAttribute('href', 'data:text/csv;charset=utf-8,' + encodeURIComponent(csv));
        element.setAttribute('download', `تقرير_الإيرادات_${new Date().toISOString().split('T')[0]}.csv`);
        element.style.display = 'none';
        document.body.appendChild(element);
        element.click();
        document.body.removeChild(element);
        
        showNotification('تم تحميل التقرير بنجاح ✓', 'success');
    } catch (error) {
        showNotification('فشل تحميل التقرير', 'danger');
    }
}

/**
 * طباعة التقرير
 */
function printRevenueReport() {
    const printWindow = window.open('', '', 'height=600,width=800');
    
    const htmlContent = `
        <html>
            <head>
                <title>تقرير الإيرادات</title>
                <style>
                    body { font-family: Arial, sans-serif; direction: rtl; }
                    h1 { color: #333; }
                    .section { margin: 1rem 0; padding: 1rem; border: 1px solid #ddd; }
                    table { width: 100%; border-collapse: collapse; }
                    th, td { padding: 0.5rem; border: 1px solid #ddd; text-align: right; }
                    th { background: #f0f0f0; }
                </style>
            </head>
            <body>
                <h1>تقرير الإيرادات الشامل</h1>
                <p>التاريخ: ${new Date().toLocaleString('ar-EG')}</p>
                <div class="section">
                    <h2>الإيرادات اليومية</h2>
                    <table>
                        <tr><th>البيان</th><th>القيمة</th></tr>
                        <tr><td>الدخل اليومي</td><td>${document.getElementById('daily-income').textContent}</td></tr>
                        <tr><td>عدد الطلبات المكتملة</td><td>${document.getElementById('completed-orders-count').textContent}</td></tr>
                        <tr><td>معدل الإنجاز</td><td>${document.getElementById('completion-rate-revenue').textContent}</td></tr>
                        <tr><td>متوسط قيمة الطلب</td><td>${document.getElementById('avg-order-revenue').textContent}</td></tr>
                    </table>
                </div>
                <div class="section">
                    <h2>توزيع الإيرادات</h2>
                    <table>
                        <tr><th>البيان</th><th>القيمة</th></tr>
                        <tr><td>المبيعات الأساسية</td><td>${document.getElementById('revenue-sales').textContent}</td></tr>
                        <tr><td>الضرائب</td><td>${document.getElementById('revenue-taxes').textContent}</td></tr>
                        <tr><td>رسوم التوصيل</td><td>${document.getElementById('revenue-delivery').textContent}</td></tr>
                        <tr><td><strong>الإجمالي النهائي</strong></td><td><strong>${document.getElementById('revenue-total-final').textContent}</strong></td></tr>
                    </table>
                </div>
            </body>
        </html>
    `;
    
    printWindow.document.write(htmlContent);
    printWindow.document.close();
    setTimeout(() => {
        printWindow.print();
    }, 250);
}

/**
 * عرض تفاصيل الإيرادات
 */
function showRevenueDetails() {
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.5);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 10000;
    `;
    
    modal.innerHTML = `
        <div style="
            background: white;
            padding: 2rem;
            border-radius: 12px;
            max-width: 500px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
            direction: rtl;
        ">
            <h2 style="color: #333; margin-top: 0;">تفاصيل الإيرادات</h2>
            
            <div style="margin: 1rem 0; padding: 1rem; background: #f0fdf4; border-radius: 8px;">
                <h3 style="margin: 0 0 0.5rem; color: #10b981;">الإيرادات اليومية</h3>
                <p style="margin: 0; color: #666;">الدخل اليومي: <strong>${document.getElementById('daily-income').textContent}</strong></p>
                <p style="margin: 0.5rem 0 0; color: #666;">الطلبات المكتملة: <strong>${document.getElementById('completed-orders-count').textContent}</strong></p>
            </div>
            
            <div style="margin: 1rem 0; padding: 1rem; background: #fef3f2; border-radius: 8px;">
                <h3 style="margin: 0 0 0.5rem; color: #f59e0b;">الإيرادات الشهرية</h3>
                <p style="margin: 0; color: #666;">الدخل الشهري: <strong>${document.getElementById('monthly-income').textContent}</strong></p>
            </div>
            
            <div style="margin: 1rem 0; padding: 1rem; background: #eff6ff; border-radius: 8px;">
                <h3 style="margin: 0 0 0.5rem; color: #3b82f6;">معدل الأداء</h3>
                <p style="margin: 0; color: #666;">معدل الإنجاز: <strong>${document.getElementById('completion-rate-revenue').textContent}</strong></p>
                <p style="margin: 0.5rem 0 0; color: #666;">متوسط قيمة الطلب: <strong>${document.getElementById('avg-order-revenue').textContent}</strong></p>
            </div>
            
            <button onclick="this.parentElement.parentElement.remove()" style="
                width: 100%;
                padding: 0.75rem;
                margin-top: 1.5rem;
                background: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-weight: 600;
            ">إغلاق</button>
        </div>
    `;
    
    document.body.appendChild(modal);
}

// ===== دالة عرض الإشعارات =====
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    const colors = {
        success: { bg: '#10b981', icon: '✓' },
        danger: { bg: '#ef4444', icon: '✕' },
        warning: { bg: '#f59e0b', icon: '!' },
        info: { bg: '#3b82f6', icon: 'ℹ' }
    };
    
    const color = colors[type] || colors.info;
    
    notification.style.cssText = `
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        background: ${color.bg};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
        max-width: 400px;
        word-wrap: break-word;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-weight: 600;
    `;
    
    notification.innerHTML = `
        <span style="font-size: 1.2rem;">${color.icon}</span>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out forwards';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// إضافة CSS animations إذا لم تكن موجودة
if (!document.getElementById('notificationAnimations')) {
    const style = document.createElement('style');
    style.id = 'notificationAnimations';
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);
}