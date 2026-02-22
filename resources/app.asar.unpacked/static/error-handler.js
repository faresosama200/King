// ===== نظام معالجة الأخطاء المتقدم =====
/**
 * نظام شامل لمعالجة الأخطاء وعرضها بالعربية
 * يوفر رسائل واضحة وودية للمستخدم
 */

class ErrorHandler {
    static errorMessages = {
        // أخطاء الاتصال
        'CONNECTION_ERROR': 'فشل الاتصال بالخادم. تحقق من الإنترنت.',
        'TIMEOUT_ERROR': 'انتهت مهلة الانتظار. يرجى المحاولة لاحقاً.',
        'NETWORK_ERROR': 'خطأ في الشبكة. تحقق من اتصالك.',
        
        // أخطاء التحقق
        'VALIDATION_ERROR': 'البيانات المدخلة غير صحيحة.',
        'MISSING_FIELD': 'يرجى ملء جميع الحقول المطلوبة.',
        'INVALID_EMAIL': 'البريد الإلكتروني غير صحيح.',
        'INVALID_PHONE': 'رقم الهاتف غير صحيح.',
        'INVALID_NUMBER': 'القيمة المدخلة ليست رقماً صحيحاً.',
        
        // أخطاء قاعدة البيانات
        'DATABASE_ERROR': 'حدث خطأ في قاعدة البيانات. يرجى المحاولة لاحقاً.',
        'DUPLICATE_ERROR': 'هذا العنصر موجود بالفعل.',
        'NOT_FOUND': 'العنصر المطلوب غير موجود.',
        'INTEGRITY_ERROR': 'البيانات تتعارض مع بيانات موجودة.',
        
        // أخطاء الصلاحيات
        'FORBIDDEN': 'ليس لديك صلاحية للقيام بهذا الإجراء.',
        'UNAUTHORIZED': 'يجب تسجيل الدخول أولاً.',
        
        // أخطاء العمليات
        'OPERATION_FAILED': 'فشلت العملية. يرجى المحاولة لاحقاً.',
        'DELETE_FAILED': 'فشل حذف العنصر.',
        'UPDATE_FAILED': 'فشل تحديث البيانات.',
        'CREATE_FAILED': 'فشل إنشاء البيانات الجديدة.',
        
        // أخطاء أخرى
        'UNKNOWN_ERROR': 'حدث خطأ غير متوقع.',
        'INVALID_REQUEST': 'الطلب غير صحيح.',
        'SERVER_ERROR': 'خطأ في الخادم.'
    };
    
    static errorLevels = {
        'danger': { color: '#dc3545', icon: 'fa-circle-exclamation' },
        'warning': { color: '#ffc107', icon: 'fa-triangle-exclamation' },
        'info': { color: '#0dcaf0', icon: 'fa-circle-info' },
        'success': { color: '#198754', icon: 'fa-check-circle' }
    };
    
    /**
     * معالجة الخطأ وتحويله إلى رسالة واضحة
     */
    static handle(error, defaultMessage = null) {
        console.error('❌ حدث خطأ:', error);
        
        let message = defaultMessage || this.errorMessages['UNKNOWN_ERROR'];
        let level = 'danger';
        
        // معالجة أخطاء الشبكة
        if (!navigator.onLine) {
            message = this.errorMessages['NETWORK_ERROR'];
        }
        
        // معالجة أخطاء الـ API
        if (error.response) {
            const status = error.response.status;
            const data = error.response.data;
            
            // استخراج رسالة الخطأ من الاستجابة
            if (data && data.message) {
                message = data.message;
            } else if (data && data.error) {
                message = data.error;
            }
            
            // تحديد مستوى الخطأ بناءً على حالة HTTP
            if (status === 400) {
                level = 'warning';
                message = message || this.errorMessages['VALIDATION_ERROR'];
            } else if (status === 404) {
                message = message || this.errorMessages['NOT_FOUND'];
            } else if (status === 403) {
                message = this.errorMessages['FORBIDDEN'];
            } else if (status >= 500) {
                message = message || this.errorMessages['SERVER_ERROR'];
            }
        }
        
        // معالجة أخطاء التحقق من الصيغة
        if (error.message && error.message.includes('validation')) {
            message = this.errorMessages['VALIDATION_ERROR'];
            level = 'warning';
        }
        
        return { message, level };
    }
    
    /**
     * عرض رسالة الخطأ
     */
    static show(error, customMessage = null) {
        const { message, level } = this.handle(error, customMessage);
        showNotification(message, level);
    }
    
    /**
     * التحقق من صحة البيانات المدخلة
     */
    static validate(data, rules) {
        const errors = {};
        
        for (const [field, rule] of Object.entries(rules)) {
            const value = data[field];
            
            // التحقق من الحقول المطلوبة
            if (rule.required && (!value || value === '')) {
                errors[field] = `${field} مطلوب`;
                continue;
            }
            
            // التحقق من النوع
            if (rule.type === 'email' && value) {
                if (!this.isValidEmail(value)) {
                    errors[field] = this.errorMessages['INVALID_EMAIL'];
                }
            }
            
            // التحقق من الهاتف
            if (rule.type === 'phone' && value) {
                if (!this.isValidPhone(value)) {
                    errors[field] = this.errorMessages['INVALID_PHONE'];
                }
            }
            
            // التحقق من الأرقام
            if (rule.type === 'number' && value) {
                if (isNaN(value)) {
                    errors[field] = this.errorMessages['INVALID_NUMBER'];
                }
                
                if (rule.min !== undefined && value < rule.min) {
                    errors[field] = `${field} يجب أن يكون على الأقل ${rule.min}`;
                }
                
                if (rule.max !== undefined && value > rule.max) {
                    errors[field] = `${field} لا يجب أن يتجاوز ${rule.max}`;
                }
            }
            
            // التحقق من طول النص
            if (rule.minLength && value && value.length < rule.minLength) {
                errors[field] = `${field} يجب أن يكون على الأقل ${rule.minLength} حرف`;
            }
            
            if (rule.maxLength && value && value.length > rule.maxLength) {
                errors[field] = `${field} لا يجب أن يتجاوز ${rule.maxLength} حرف`;
            }
        }
        
        return Object.keys(errors).length === 0 ? null : errors;
    }
    
    /**
     * التحقق من صحة البريد الإلكتروني
     */
    static isValidEmail(email) {
        const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
        return pattern.test(email);
    }
    
    /**
     * التحقق من صحة رقم الهاتف
     */
    static isValidPhone(phone) {
        const pattern = /^[\d\s\-\+\(\)]{7,}$/;
        return pattern.test(phone);
    }
    
    /**
     * عرض أخطاء النموذج
     */
    static showFormErrors(errors) {
        // إخفاء جميع رسائل الخطأ السابقة
        document.querySelectorAll('.form-error').forEach(el => el.remove());
        
        // عرض الأخطاء الجديدة
        for (const [field, message] of Object.entries(errors)) {
            const input = document.getElementById(field);
            if (input) {
                // إضافة الفئة error للحقل
                input.classList.add('is-invalid');
                
                // عرض رسالة الخطأ تحت الحقل
                const errorDiv = document.createElement('div');
                errorDiv.className = 'form-error invalid-feedback d-block';
                errorDiv.textContent = message;
                input.parentElement.appendChild(errorDiv);
            }
        }
    }
    
    /**
     * إزالة أخطاء النموذج عند التركيز على الحقل
     */
    static clearFieldError(fieldId) {
        const input = document.getElementById(fieldId);
        if (input) {
            input.classList.remove('is-invalid');
            const errorDiv = input.parentElement.querySelector('.form-error');
            if (errorDiv) {
                errorDiv.remove();
            }
        }
    }
}

/**
 * دالة مساعدة عامة لعرض الإشعارات مع معالجة الأخطاء
 */
function showErrorNotification(error, customMessage = null) {
    ErrorHandler.show(error, customMessage);
}

/**
 * دالة للتعامل مع أخطاء API بشكل موحد
 */
async function apiCallWithErrorHandling(endpoint, options = {}) {
    try {
        const defaultOptions = {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            ...options
        };
        
        const response = await fetch(`http://localhost:5000/api${endpoint}`, defaultOptions);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw {
                response: {
                    status: response.status,
                    data: errorData || { message: `خطأ HTTP: ${response.status}` }
                }
            };
        }
        
        const data = await response.json();
        
        // التحقق من استجابة الخادم
        if (data.success === false) {
            throw {
                response: {
                    status: 400,
                    data: data
                }
            };
        }
        
        return data;
    } catch (error) {
        ErrorHandler.show(error);
        throw error;
    }
}

/**
 * دالة للتعامل الآمن مع العمليات غير المتزامنة
 */
async function safeAsyncOperation(operation, successMessage = null, errorMessage = null) {
    try {
        const result = await operation();
        if (successMessage) {
            showNotification(successMessage, 'success');
        }
        return result;
    } catch (error) {
        if (errorMessage) {
            showErrorNotification(error, errorMessage);
        } else {
            showErrorNotification(error);
        }
        throw error;
    }
}
