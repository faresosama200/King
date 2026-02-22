// ===== الدوال المفقودة الأساسية =====

// دالة تحميل إحصائيات لوحة التحكم
async function loadDashboardStats() {
    try {
        const response = await fetch(`${API_URL}/dashboard/stats`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // تحديث العناصر
            if (document.getElementById('total-orders')) {
                document.getElementById('total-orders').textContent = data.total_orders_today || 0;
            }
            if (document.getElementById('total-orders-month')) {
                document.getElementById('total-orders-month').textContent = data.total_orders_month || 0;
            }
            if (document.getElementById('daily-income')) {
                document.getElementById('daily-income').textContent = (data.daily_revenue || 0).toFixed(2) + ' ج.م';
            }
            if (document.getElementById('monthly-income')) {
                document.getElementById('monthly-income').textContent = (data.monthly_revenue || 0).toFixed(2) + ' ج.م';
            }
        }
    } catch (error) {
        console.error('❌ خطأ في تحميل الإحصائيات:', error);
    }
}

// دالة التحقق من حالة النظام
async function checkSystemStatus() {
    try {
        const response = await fetch(`${API_URL}/system/status`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('✅ حالة النظام:', data.status);
        }
    } catch (error) {
        console.warn('⚠️ تحذير في حالة النظام:', error);
    }
}

// دالة تحميل الإعدادات المحفوظة
function loadSettings() {
    try {
        const savedSettings = localStorage.getItem('restaurantSettings');
        if (savedSettings) {
            const settings = JSON.parse(savedSettings);
            console.log('✓ تم تحميل الإعدادات المحفوظة');
        }
    } catch (error) {
        console.error('خطأ في تحميل الإعدادات:', error);
    }
}

// دالة إرسال طلب جديد
async function submitOrder(orderData) {
    try {
        const response = await fetch(`${API_URL}/orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(orderData)
        });
        
        if (response.ok) {
            const data = await response.json();
            showNotification('✓ تم إنشاء الطلب بنجاح', 'success');
            return data;
        } else {
            showNotification('❌ فشل إنشاء الطلب', 'danger');
            return null;
        }
    } catch (error) {
        console.error('خطأ في إرسال الطلب:', error);
        showNotification('حدث خطأ في الاتصال', 'danger');
        return null;
    }
}

// دالة تحميل قائمة الطعام
async function loadMenuItems() {
    try {
        const response = await fetch(`${API_URL}/menu/items`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            return data.items || [];
        }
        return [];
    } catch (error) {
        console.error('خطأ في تحميل القائمة:', error);
        showNotification('فشل تحميل قائمة الطعام', 'danger');
        return [];
    }
}

// دالة تحميل الطلبات
async function loadOrders() {
    try {
        const response = await fetch(`${API_URL}/orders`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            return data.orders || [];
        }
        return [];
    } catch (error) {
        console.error('خطأ في تحميل الطلبات:', error);
        return [];
    }
}

// دالة تحديث الطلب
async function updateOrder(orderId, updateData) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updateData)
        });
        
        if (response.ok) {
            showNotification('✓ تم تحديث الطلب بنجاح', 'success');
            return true;
        } else {
            showNotification('❌ فشل تحديث الطلب', 'danger');
            return false;
        }
    } catch (error) {
        console.error('خطأ في تحديث الطلب:', error);
        showNotification('حدث خطأ في الاتصال', 'danger');
        return false;
    }
}

// دالة القيام بتصرف ما على الطلب
async function performOrderAction(orderId, action) {
    try {
        const response = await fetch(`${API_URL}/orders/${orderId}/${action}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const actionNames = {
                'complete': 'إكمال',
                'cancel': 'إلغاء',
                'start': 'بدء',
                'approve': 'الموافقة'
            };
            showNotification(`✓ تم ${actionNames[action] || action} الطلب بنجاح`, 'success');
            loadOrders(); // إعادة تحميل الطلبات
            return true;
        } else {
            showNotification('❌ فشلت العملية', 'danger');
            return false;
        }
    } catch (error) {
        console.error('خطأ في تنفيذ الإجراء:', error);
        showNotification('حدث خطأ في الاتصال', 'danger');
        return false;
    }
}

// دالة حفظ الإعدادات
function saveSettings(settings) {
    try {
        localStorage.setItem('restaurantSettings', JSON.stringify(settings));
        showNotification('✓ تم حفظ الإعدادات بنجاح', 'success');
    } catch (error) {
        console.error('خطأ في حفظ الإعدادات:', error);
        showNotification('فشل حفظ الإعدادات', 'danger');
    }
}

// ===== تحميل الأحجام المتاحة =====
async function loadSizes() {
    try {
        const response = await fetch(`${API_URL}/sizes`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('✅ تم تحميل الأحجام:', data);
            return data;
        } else {
            console.error('❌ فشل تحميل الأحجام');
            return [];
        }
    } catch (error) {
        console.error('❌ خطأ في تحميل الأحجام:', error);
        return [];
    }
}
