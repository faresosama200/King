// ===== نظام طباعة الفواتير التلقائي =====

// متغير لتتبع حالة الطباعة
let printingStates = {};

/**
 * فتح نموذج معاينة الفاتورة
 */
async function previewReceipt(orderId) {
    try {
        showLoadingSpinner('جاري تحضير الفاتورة...');
        
        const response = await fetch(`/api/orders/${orderId}/receipt`);
        const data = await response.json();
        
        if (data.success) {
            showReceiptPreview(data.data.receipt_html, data.data.order_number);
            hideLoadingSpinner();
        } else {
            showErrorMessage('فشل تحميل الفاتورة: ' + data.message);
        }
    } catch (error) {
        console.error('❌ خطأ في معاينة الفاتورة:', error);
        showErrorMessage('خطأ في تحميل الفاتورة');
    }
}

/**
 * عرض معاينة الفاتورة في نموذج
 */
function showReceiptPreview(receiptHtml, orderNumber) {
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.id = 'receiptPreviewModal';
    modal.setAttribute('tabindex', '-1');
    
    modal.innerHTML = `
        <div class="modal-dialog modal-lg">
            <div class="modal-content">
                <div class="modal-header bg-primary text-white">
                    <h5 class="modal-title">معاينة الفاتورة - ${orderNumber}</h5>
                    <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body" style="max-height: 70vh; overflow-y: auto;">
                    <div id="receiptContent" style="background: white; padding: 20px;">
                        ${receiptHtml}
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">إغلاق</button>
                    <button type="button" class="btn btn-primary" onclick="printReceiptDirect('${orderNumber}')">
                        <i class="fas fa-print"></i> طباعة
                    </button>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    const modalInstance = new bootstrap.Modal(modal);
    modalInstance.show();
    
    // حذف النموذج عند إغلاقه
    modal.addEventListener('hidden.bs.modal', () => {
        modal.remove();
    });
}

/**
 * طباعة الفاتورة مباشرة
 */
async function printReceipt(orderId) {
    try {
        showLoadingSpinner('جاري طباعة الفاتورة...');
        
        const response = await fetch(`/api/orders/${orderId}/print-receipt`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            // حفظ الحالة
            printingStates[orderId] = {
                success: true,
                timestamp: new Date().toISOString(),
                message: 'تم طباعة الفاتورة بنجاح'
            };
            
            showSuccessMessage('✓ تم طباعة الفاتورة بنجاح');
            
            // فتح نافذة الطباعة
            const printWindow = window.open('', '', 'height=600,width=800');
            printWindow.document.write(data.data.receipt_html);
            printWindow.document.close();
            
            // تحديث المؤشر للطلب
            updateOrderPrintStatus(orderId);
            
            hideLoadingSpinner();
        } else {
            showErrorMessage('فشل طباعة الفاتورة: ' + data.message);
        }
    } catch (error) {
        console.error('❌ خطأ في طباعة الفاتورة:', error);
        showErrorMessage('خطأ في طباعة الفاتورة');
    }
}

/**
 * طباعة مباشرة من المعاينة
 */
function printReceiptDirect(orderNumber) {
    const receiptContent = document.getElementById('receiptContent');
    if (receiptContent) {
        const printWindow = window.open('', '', 'height=600,width=800');
        printWindow.document.write(receiptContent.innerHTML);
        printWindow.document.close();
        printWindow.print();
    }
}

/**
 * الطباعة التلقائية عند الحالة قيد الانتظار
 */
async function autoPrintOnPending(orderId) {
    try {
        const response = await fetch(`/api/orders/${orderId}/auto-print`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            console.log('✓ تم الطباعة التلقائية للطلب:', orderId);
            
            // حفظ الحالة
            printingStates[orderId] = {
                success: true,
                timestamp: new Date().toISOString(),
                auto: true
            };
            
            // فتح نافذة الطباعة بهدوء
            const printWindow = window.open('', '', 'height=600,width=800');
            printWindow.document.write(data.data.receipt_html);
            printWindow.document.close();
            
            // نشغيل الطباعة تلقائياً
            printWindow.onload = function() {
                setTimeout(() => {
                    printWindow.print();
                }, 500);
                setTimeout(() => {
                    printWindow.close();
                }, 2000);
            };
            
            // تحديث المؤشر
            updateOrderPrintStatus(orderId);
        }
    } catch (error) {
        console.error('❌ خطأ في الطباعة التلقائية:', error);
    }
}

/**
 * طباعة جميع فواتير الطلبات قيد الانتظار
 */
async function printAllPendingReceipts() {
    try {
        showLoadingSpinner('جاري طباعة جميع الفواتير...');
        
        const response = await fetch('/api/orders/print-all-pending', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        hideLoadingSpinner();
        
        if (data.success) {
            showSuccessMessage(`✓ ${data.message}`);
            
            // تحديث جميع الطلبات
            if (data.data.results) {
                data.data.results.forEach(result => {
                    console.log(`طلب ${result.order_number}: ${result.success ? '✓ تم' : '✗ فشل'}`);
                });
            }
            
            // إعادة تحميل قائمة الطلبات
            updateAllOrdersStatus();
        } else {
            showErrorMessage(data.message);
        }
    } catch (error) {
        console.error('❌ خطأ في طباعة الفواتير:', error);
        showErrorMessage('خطأ في طباعة الفواتير');
    }
}

/**
 * تحديث حالة الطباعة للطلب
 */
function updateOrderPrintStatus(orderId) {
    const orderElement = document.querySelector(`[data-order-id="${orderId}"]`);
    if (orderElement) {
        // إضافة مؤشر تم طباعته
        let printBadge = orderElement.querySelector('.print-badge');
        if (!printBadge) {
            printBadge = document.createElement('span');
            printBadge.className = 'print-badge';
            printBadge.innerHTML = '<i class="fas fa-check-circle text-success"></i> طُبع';
            orderElement.querySelector('.order-header')?.appendChild(printBadge);
        }
        printBadge.style.display = 'inline-block';
    }
}

/**
 * إضافة أزرار الطباعة إلى واجهة الطلب
 */
function addPrintButtonsToOrder(orderId, orderElement) {
    // البحث عن حاوية الأزرار الموجودة
    let actionButtons = orderElement.querySelector('.order-action-buttons') || 
                       orderElement.querySelector('.order-controls-section');
    
    if (!actionButtons) {
        // إنشاء حاوية جديدة إذا لم تكن موجودة
        actionButtons = document.createElement('div');
        actionButtons.className = 'order-action-buttons mt-3';
        orderElement.appendChild(actionButtons);
    }
    
    // التحقق من عدم وجود أزرار الطباعة بالفعل
    if (!actionButtons.querySelector('.print-buttons-group')) {
        const printGroup = document.createElement('div');
        printGroup.className = 'print-buttons-group d-flex gap-2 mt-2';
        printGroup.innerHTML = `
            <button class="btn btn-info btn-sm" onclick="previewReceipt(${orderId})" 
                    title="معاينة الفاتورة">
                <i class="fas fa-eye"></i> معاينة
            </button>
            <button class="btn btn-success btn-sm" onclick="printReceipt(${orderId})" 
                    title="طباعة الفاتورة">
                <i class="fas fa-print"></i> طباعة
            </button>
        `;
        actionButtons.appendChild(printGroup);
    }
}

/**
 * مراقبة الطلبات الجديدة وطباعة فواتيرها تلقائياً
 */
function startAutoPrintMonitoring(intervalSeconds = 5) {
    setInterval(async () => {
        try {
            const response = await fetch('/api/orders');
            const orders = await response.json();
            
            if (Array.isArray(orders)) {
                // البحث عن طلبات في حالة قيد الانتظار لم يتم طباعة فواتيرها بعد
                orders.forEach(order => {
                    const orderElement = document.querySelector(`[data-order-id="${order.id}"]`);
                    
                    // التحقق من حالة الطلب والطباعة
                    if (order.status === 'pending' && !order.receipt_printed && 
                        order.auto_print_enabled && orderElement) {
                        
                        // الطباعة التلقائية
                        autoPrintOnPending(order.id);
                    }
                    
                    // إضافة أزرار الطباعة إذا كانت موجودة
                    if (orderElement) {
                        addPrintButtonsToOrder(order.id, orderElement);
                    }
                });
            }
        } catch (error) {
            console.error('خطأ في مراقبة الطباعة التلقائية:', error);
        }
    }, intervalSeconds * 1000);
}

/**
 * دالة مساعدة لعرض رسالة نجاح
 */
function showSuccessMessage(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-success alert-dismissible fade show';
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        <i class="fas fa-check-circle"></i> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => alertDiv.remove(), 5000);
}

/**
 * دالة مساعدة لعرض رسالة خطأ
 */
function showErrorMessage(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-danger alert-dismissible fade show';
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        <i class="fas fa-exclamation-circle"></i> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => alertDiv.remove(), 5000);
}

/**
 * دالة مساعدة لعرض المؤشر
 */
function showLoadingSpinner(message = 'جاري التحميل...') {
    let spinner = document.getElementById('loadingSpinner');
    if (!spinner) {
        spinner = document.createElement('div');
        spinner.id = 'loadingSpinner';
        spinner.innerHTML = `
            <div class="spinner-overlay">
                <div class="spinner-content">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">جاري التحميل...</span>
                    </div>
                    <p class="mt-3">${message}</p>
                </div>
            </div>
        `;
        document.body.appendChild(spinner);
    }
}

/**
 * إخفاء المؤشر
 */
function hideLoadingSpinner() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) spinner.remove();
}

// ===== تطبيق الأنماط CSS للطباعة =====
const printStyles = `
<style>
.print-badge {
    display: inline-block;
    margin-right: 10px;
    padding: 4px 8px;
    background: #28a745;
    color: white;
    border-radius: 4px;
    font-size: 12px;
}

.print-buttons-group {
    margin-top: 10px;
}

.spinner-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
}

.spinner-content {
    background: white;
    padding: 30px;
    border-radius: 8px;
    text-align: center;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

@media print {
    .receipt-container {
        width: 80mm !important;
        margin: 0 !important;
        padding: 2mm !important;
    }
    
    body {
        margin: 0 !important;
        padding: 0 !important;
    }
}
</style>
`;

// إضافة الأنماط عند تحميل الصفحة
document.addEventListener('DOMContentLoaded', () => {
    // إضافة أنماط الطباعة
    const styleElement = document.createElement('style');
    styleElement.innerHTML = printStyles;
    document.head.appendChild(styleElement);
    
    // بدء مراقبة الطباعة التلقائية
    startAutoPrintMonitoring(5);
});

// ===== تصدير الدوال في الكائن العام =====
if (typeof window !== 'undefined') {
    window.previewReceipt = previewReceipt;
    window.printReceipt = printReceipt;
    window.printReceiptDirect = printReceiptDirect;
    window.autoPrintOnPending = autoPrintOnPending;
    window.printAllPendingReceipts = printAllPendingReceipts;
    window.startAutoPrintMonitoring = startAutoPrintMonitoring;
}
