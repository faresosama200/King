// ===== إدارة حالات الطلبات التلقائية (الواجهة الأمامية) =====

// ===== متغيرات عامة =====
let orderStatusCheckInterval = null;
let orderCountdownIntervals = {};
const STATUS_TRANSLATIONS = {
    'pending': 'قيد الانتظار',
    'preparing': 'قيد التحضير',
    'ready': 'جاهز',
    'delivering': 'جاري التوصيل',
    'delivered': 'تم التوصيل',
    'cancelled': 'ملغي'
};

const STATUS_COLORS = {
    'pending': '#FCD34D',        // أصفر
    'preparing': '#60A5FA',      // أزرق
    'ready': '#A78BFA',          // بنفسجي
    'delivering': '#34D399',     // أخضر فاتح
    'delivered': '#10B981',      // أخضر
    'cancelled': '#F87171'       // أحمر
};

const STATUS_ICONS = {
    'pending': '<i class="fas fa-clock"></i>',
    'preparing': '<i class="fas fa-fire-burner"></i>',
    'ready': '<i class="fas fa-box-open"></i>',
    'delivering': '<i class="fas fa-shipping-fast"></i>',
    'delivered': '<i class="fas fa-check-circle"></i>',
    'cancelled': '<i class="fas fa-times-circle"></i>'
};

// ===== دالة لبدء مراقبة حالات الطلبات =====
function startOrderStatusMonitoring(checkInterval = 2000) {
    console.log('🔄 بدء مراقبة حالات الطلبات...');
    
    // بدء التحديثات الدورية
    if (orderStatusCheckInterval) {
        clearInterval(orderStatusCheckInterval);
    }
    
    orderStatusCheckInterval = setInterval(() => {
        updateAllOrdersStatus();
        processStatusTransitions();
    }, checkInterval);
}

// ===== دالة لإيقاف مراقبة الحالات =====
function stopOrderStatusMonitoring() {
    if (orderStatusCheckInterval) {
        clearInterval(orderStatusCheckInterval);
        orderStatusCheckInterval = null;
        console.log('⏹ تم إيقاف مراقبة حالات الطلبات');
    }
}

// ===== دالة للحصول على معلومات حالة الطلب =====
async function getOrderStatusInfo(orderId) {
    try {
        const response = await fetch(`/api/orders/${orderId}/status-info`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        if (data.success) {
            return data.data;
        } else {
            console.error('❌ خطأ في جلب معلومات الحالة:', data.message);
            return null;
        }
    } catch (error) {
        console.error('❌ خطأ في الاتصال:', error);
        return null;
    }
}

// ===== دالة لتحديث جميع حالات الطلبات =====
async function updateAllOrdersStatus() {
    try {
        const response = await fetch('/api/orders/all-status-info', {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        if (data.success && data.data.orders) {
            data.data.orders.forEach(orderInfo => {
                updateOrderStatusDisplay(orderInfo);
                updateOrderCountdown(orderInfo);
            });
            
            // تحديث إحصائيات اللوحة الرئيسية
            updateDashboardStats();
        }
    } catch (error) {
        console.error('❌ خطأ في تحديث الحالات:', error);
    }
}

// ===== دالة لتحديث عرض حالة الطلب =====
function updateOrderStatusDisplay(orderInfo) {
    const orderElement = document.querySelector(`[data-order-id="${orderInfo.order_id}"]`);
    if (!orderElement) return;
    
    // تحديث شريط الحالة
    const statusBar = orderElement.querySelector('.status-bar');
    if (statusBar) {
        statusBar.style.backgroundColor = STATUS_COLORS[orderInfo.status];
        statusBar.innerHTML = `
            ${STATUS_ICONS[orderInfo.status]}
            <span>${orderInfo.status_ar}</span>
            ${orderInfo.is_locked ? '<i class="fas fa-lock" title="مقفل"></i>' : ''}
        `;
    }
    
    // تحديث معلومات الحالة
    const statusInfo = orderElement.querySelector('.status-info');
    if (statusInfo) {
        statusInfo.innerHTML = `
            <div class="status-details">
                <p><strong>الحالة:</strong> ${orderInfo.status_ar}</p>
                <p><strong>آخر تحديث:</strong> ${new Date(orderInfo.status_updated_at).toLocaleTimeString('ar-EG')}</p>
                ${orderInfo.is_locked ? `<p class="locked-badge"><i class="fas fa-lock"></i> مقفل - ${orderInfo.lock_reason}</p>` : ''}
                ${orderInfo.remaining_time ? `<p><strong>الوقت المتبقي:</strong> <span class="countdown">${orderInfo.remaining_time.formatted}</span></p>` : ''}
            </div>
        `;
    }
    
    // تحديث أزرار التحكم
    updateOrderControlButtons(orderInfo);
}

// ===== دالة لتحديث أزرار التحكم =====
function updateOrderControlButtons(orderInfo) {
    const orderElement = document.querySelector(`[data-order-id="${orderInfo.order_id}"]`);
    if (!orderElement) return;
    
    const buttonsContainer = orderElement.querySelector('.order-control-buttons');
    if (!buttonsContainer) return;
    
    let buttons = `<button class="btn btn-sm btn-info" onclick="toggleOrderAutoStatus(${orderInfo.order_id}, ${!orderInfo.auto_status_enabled})">
        ${orderInfo.auto_status_enabled ? '⏸ تعطيل التلقائي' : '▶ تفعيل التلقائي'}
    </button>`;
    
    if (!orderInfo.is_locked) {
        buttons += `<button class="btn btn-sm btn-warning" onclick="lockOrderManually(${orderInfo.order_id})">
            🔒 قفل الطلب
        </button>`;
    } else {
        buttons += `<button class="btn btn-sm btn-secondary" onclick="unlockOrderManually(${orderInfo.order_id})">
            🔓 فتح القفل
        </button>`;
    }
    
    // إضافة زر العرض التفاصيلي
    buttons += `<button class="btn btn-sm btn-primary" onclick="showOrderStatusHistory(${orderInfo.order_id})">
        📋 سجل الحالة
    </button>`;
    
    buttonsContainer.innerHTML = buttons;
}

// ===== دالة تحديث العداد (Countdown) =====
function updateOrderCountdown(orderInfo) {
    if (!orderInfo.remaining_time || orderInfo.is_locked) return;
    
    const orderId = orderInfo.order_id;
    
    // وقف العداد السابق إن وجد
    if (orderCountdownIntervals[orderId]) {
        clearInterval(orderCountdownIntervals[orderId]);
    }
    
    // بدء عداد جديد
    let remainingSeconds = Math.ceil(orderInfo.remaining_time.total_seconds);
    
    orderCountdownIntervals[orderId] = setInterval(() => {
        const countdownElement = document.querySelector(`[data-order-id="${orderId}"] .countdown`);
        if (!countdownElement || remainingSeconds <= 0) {
            clearInterval(orderCountdownIntervals[orderId]);
            delete orderCountdownIntervals[orderId];
            return;
        }
        
        remainingSeconds--;
        const minutes = Math.floor(remainingSeconds / 60);
        const seconds = remainingSeconds % 60;
        countdownElement.textContent = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
        
        // تغيير اللون عندما يتبقى 30 ثانية
        if (remainingSeconds === 30) {
            showNotification('⏰ تنبيه', `الطلب ${orderInfo.order_number} على وشك تغيير الحالة!`, 'warning');
        }
    }, 1000);
}

// ===== دالة معالجة تغيير الحالات =====
async function processStatusTransitions() {
    try {
        const response = await fetch('/api/orders/process-status-changes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        if (data.success && data.data.processed_count > 0) {
            console.log(`✓ تم معالجة ${data.data.processed_count} طلب`);
            
            // عرض تنبيهات للطلبات المعالجة
            data.data.data.orders.forEach(order => {
                const message = `تم تغيير الطلب ${order.order_number} من ${STATUS_TRANSLATIONS[order.old_status]} إلى ${order.new_status_ar}`;
                showNotification('✓ تحديث حالة', message, 'info');
                
                // تشغيل صوت تنبيه إذا كان متفعل
                playNotificationSound();
                
                // إذا تم قفل الطلب، عرض رسالة خاصة
                if (order.is_locked) {
                    showNotification('🔒 مقفل', `الطلب ${order.order_number} تم إكماله وقفله`, 'success');
                }
            });
        }
    } catch (error) {
        console.error('❌ خطأ في معالجة الحالات:', error);
    }
}

// ===== دالة لقفل الطلب يدوياً =====
async function lockOrderManually(orderId) {
    const reason = prompt('أدخل سبب القفل:') || 'قفل يدوي';
    
    try {
        const response = await fetch(`/api/orders/${orderId}/lock`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ reason })
        });
        
        const data = await response.json();
        if (data.success) {
            showNotification('✓ نجح', 'تم قفل الطلب بنجاح', 'success');
            updateOrderStatusDisplay(data.data);
        } else {
            showNotification('❌ خطأ', data.message, 'error');
        }
    } catch (error) {
        console.error('❌ خطأ:', error);
        showNotification('❌ خطأ', 'فشل قفل الطلب', 'error');
    }
}

// ===== دالة لفتح قفل الطلب يدوياً =====
async function unlockOrderManually(orderId) {
    if (!confirm('هل تريد فتح قفل هذا الطلب؟')) return;
    
    try {
        const response = await fetch(`/api/orders/${orderId}/unlock`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        if (data.success) {
            showNotification('✓ نجح', 'تم فتح قفل الطلب بنجاح', 'success');
            updateOrderStatusDisplay(data.data);
        } else {
            showNotification('❌ خطأ', data.message, 'error');
        }
    } catch (error) {
        console.error('❌ خطأ:', error);
        showNotification('❌ خطأ', 'فشل فتح قفل الطلب', 'error');
    }
}

// ===== دالة تبديل الحالة التلقائية =====
async function toggleOrderAutoStatus(orderId, enabled) {
    try {
        const response = await fetch(`/api/orders/${orderId}/auto-status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ enabled })
        });
        
        const data = await response.json();
        if (data.success) {
            const message = enabled ? 'تم تفعيل الحالة التلقائية' : 'تم تعطيل الحالة التلقائية';
            showNotification('✓ نجح', message, 'success');
            updateOrderStatusDisplay(data.data);
        } else {
            showNotification('❌ خطأ', data.message, 'error');
        }
    } catch (error) {
        console.error('❌ خطأ:', error);
        showNotification('❌ خطأ', 'فشل تغيير الحالة التلقائية', 'error');
    }
}

// ===== دالة عرض سجل تغيير الحالات =====
function showOrderStatusHistory(orderId) {
    const orderElement = document.querySelector(`[data-order-id="${orderId}"]`);
    if (!orderElement) return;
    
    const statusInfo = orderElement.querySelector('.status-info');
    if (!statusInfo) return;
    
    const historyText = statusInfo.innerHTML;
    
    // إنشاء modal لعرض التفاصيل
    const modal = `
        <div class="modal fade" id="statusHistoryModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">سجل تغيير الحالات</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div id="historyContent"></div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modal);
    
    // جلب التفاصيل الكاملة للطلب
    getOrderStatusInfo(orderId).then(orderInfo => {
        if (orderInfo && orderInfo.transition_history) {
            let historyHTML = '<div class="timeline">';
            
            orderInfo.transition_history.forEach((entry, index) => {
                const timestamp = new Date(entry.timestamp).toLocaleString('ar-EG');
                historyHTML += `
                    <div class="timeline-item">
                        <div class="timeline-marker"></div>
                        <div class="timeline-content">
                            <h6>${entry.from_status} → ${entry.to_status}</h6>
                            <p><strong>الحالة:</strong> ${entry.status_ar}</p>
                            <p><strong>الوقت:</strong> ${timestamp}</p>
                            <p><strong>السبب:</strong> ${entry.reason}</p>
                        </div>
                    </div>
                `;
            });
            
            historyHTML += '</div>';
            document.getElementById('historyContent').innerHTML = historyHTML;
        }
    });
    
    const modal_instance = new bootstrap.Modal(document.getElementById('statusHistoryModal'));
    modal_instance.show();
    
    // تنظيف بعد الإغلاق
    document.getElementById('statusHistoryModal').addEventListener('hidden.bs.modal', () => {
        document.getElementById('statusHistoryModal').remove();
    });
}

// ===== دالة تحديث إحصائيات اللوحة الرئيسية =====
function updateDashboardStats() {
    const statsElements = {
        'pending': document.getElementById('stat-pending'),
        'preparing': document.getElementById('stat-preparing'),
        'ready': document.getElementById('stat-ready'),
        'delivering': document.getElementById('stat-delivering'),
        'delivered': document.getElementById('stat-delivered'),
        'cancelled': document.getElementById('stat-cancelled')
    };
    
    // جلب الإحصائيات
    fetch('/api/orders/?page=1')
        .then(response => response.json())
        .then(data => {
            if (data.data && data.data.orders) {
                const stats = {
                    'pending': 0,
                    'preparing': 0,
                    'ready': 0,
                    'delivering': 0,
                    'delivered': 0,
                    'cancelled': 0
                };
                
                data.data.orders.forEach(order => {
                    if (stats.hasOwnProperty(order.status)) {
                        stats[order.status]++;
                    }
                });
                
                // تحديث العناصر
                Object.keys(stats).forEach(status => {
                    if (statsElements[status]) {
                        statsElements[status].textContent = stats[status];
                    }
                });
            }
        })
        .catch(error => console.error('❌ خطأ في تحديث الإحصائيات:', error));
}

// ===== دالة عرض إشعار =====
function showNotification(title, message, type = 'info') {
    const container = document.getElementById('notificationContainer');
    if (!container) return;
    
    const colors = {
        'success': 'success',
        'error': 'danger',
        'warning': 'warning',
        'info': 'info'
    };
    
    const alert = `
        <div class="alert alert-${colors[type]} alert-dismissible fade show" role="alert">
            <strong>${title}</strong><br>${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', alert);
    
    // إزالة تلقائية بعد 5 ثوانٍ
    setTimeout(() => {
        const alerts = container.querySelectorAll('.alert');
        if (alerts.length > 0) {
            alerts[0].remove();
        }
    }, 5000);
}

// ===== دالة تشغيل صوت التنبيه =====
function playNotificationSound() {
    // يمكن إضافة ملف صوت هنا
    // const audio = new Audio('/static/notification.mp3');
    // audio.play().catch(error => console.error('خطأ في تشغيل الصوت:', error));
    
    // أو استخدام Web Audio API
    try {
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
    } catch (error) {
        console.log('تنبيه صوتي غير متاح');
    }
}

// ===== التهيئة عند تحميل الصفحة =====
document.addEventListener('DOMContentLoaded', () => {
    console.log('📊 تم بدء نظام إدارة حالات الطلبات');
    startOrderStatusMonitoring(2000); // تحديث كل ثانيتين
});

// ===== إيقاف المراقبة عند إغلاق الصفحة =====
window.addEventListener('beforeunload', () => {
    stopOrderStatusMonitoring();
});
