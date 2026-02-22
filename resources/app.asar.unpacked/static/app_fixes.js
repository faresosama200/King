// إصلاحات لملف app.js

// استبدال loadAdminInfo
function loadAdminInfo() {
    console.log('✓ زر المدير موجود في الأعلى');
}

// استبدال checkSystemStatus
async function checkSystemStatus() {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (response.ok) {
            console.log('✅ النظام يعمل بشكل صحيح');
        }
    } catch (error) {
        console.warn('⚠️ لا يمكن الوصول إلى الخادم');
    }
}

// استبدال loadDashboardStats
async function loadDashboardStats() {
    try {
        const response = await fetch(`${API_URL}/dashboard/stats`);
        const data = await response.json();
        
        const totalOrders = document.getElementById('total-orders');
        const totalRevenue = document.getElementById('total-revenue');
        const totalCompleted = document.getElementById('total-completed');
        const totalPending = document.getElementById('total-pending');
        
        if (totalOrders) totalOrders.textContent = data.total_orders_today;
        if (totalRevenue) totalRevenue.textContent = `${data.total_revenue_today.toFixed(2)} ج.م`;
        if (totalCompleted) totalCompleted.textContent = data.completed_orders;
        if (totalPending) totalPending.textContent = data.pending_orders;
        
    } catch (error) {
        console.error('❌ خطأ في تحميل الإحصائيات:', error);
    }
}
