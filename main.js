// منصة الاستثمار - JavaScript الأساسي

// تهيئة التطبيق عند تحميل الصفحة
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// تهيئة التطبيق
function initializeApp() {
    initializeModals();
    initializeCountdowns();
    initializeFormValidation();
    initializeTooltips();
    initializeCopyButtons();
    initializeWelcomeModal();
    initializeNotifications();
    initializeLiveTransactions();
}

// تهيئة النوافذ المنبثقة
function initializeModals() {
    // تهيئة جميع النوافذ المنبثقة
    var modals = document.querySelectorAll('.modal');
    modals.forEach(function(modal) {
        new bootstrap.Modal(modal);
    });
}

// تهيئة العد التنازلي
function initializeCountdowns() {
    // العد التنازلي للطلبات (24 ساعة)
    const orderCountdowns = document.querySelectorAll('[data-countdown]');
    orderCountdowns.forEach(function(countdown) {
        startCountdown(countdown);
    });

    // العد التنازلي للإيداع (15 دقيقة)
    const depositCountdown = document.getElementById('countdown');
    if (depositCountdown) {
        startDepositCountdown();
    }
}

// بدء العد التنازلي للطلبات
function startCountdown(element) {
    const endTime = new Date(element.getAttribute('data-countdown')).getTime();
    
    function updateCountdown() {
        const now = new Date().getTime();
        const timeLeft = endTime - now;
        
        if (timeLeft > 0) {
            const hours = Math.floor(timeLeft / (1000 * 60 * 60));
            const minutes = Math.floor((timeLeft % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((timeLeft % (1000 * 60)) / 1000);
            
            const hoursElement = element.querySelector('.hours');
            const minutesElement = element.querySelector('.minutes');
            const secondsElement = element.querySelector('.seconds');
            
            if (hoursElement) hoursElement.textContent = hours.toString().padStart(2, '0');
            if (minutesElement) minutesElement.textContent = minutes.toString().padStart(2, '0');
            if (secondsElement) secondsElement.textContent = seconds.toString().padStart(2, '0');
        } else {
            element.innerHTML = '<div class="alert alert-success"><i class="fas fa-check-circle me-2"></i>انتهى العد التنازلي! أعد تحميل الصفحة</div>';
            clearInterval(countdownInterval);
        }
    }
    
    updateCountdown();
    const countdownInterval = setInterval(updateCountdown, 1000);
}

// العد التنازلي للإيداع (15 دقيقة)
function startDepositCountdown() {
    let timeLeft = 15 * 60; // 15 دقيقة بالثواني
    
    function updateDepositCountdown() {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        
        const countdownElement = document.getElementById('countdown');
        if (countdownElement) {
            countdownElement.textContent = 
                `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }
        
        if (timeLeft > 0) {
            timeLeft--;
        } else {
            showNotification('انتهت المدة المحددة! يرجى المحاولة مرة أخرى', 'warning');
            setTimeout(function() {
                window.location.href = '/deposit';
            }, 2000);
        }
    }
    
    updateDepositCountdown();
    setInterval(updateDepositCountdown, 1000);
}

// تهيئة التحقق من النماذج
function initializeFormValidation() {
    // التحقق من رقم الهاتف المصري
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    if (phoneInputs && phoneInputs.length > 0) {
        phoneInputs.forEach(function(input) {
            if (input) {
                input.addEventListener('input', function() {
                    validateEgyptianPhone(this);
                });
            }
        });
    }

    // التحقق من تطابق كلمات المرور
    const passwordConfirmInputs = document.querySelectorAll('input[name="confirm_password"]');
    if (passwordConfirmInputs && passwordConfirmInputs.length > 0) {
        passwordConfirmInputs.forEach(function(input) {
            if (input) {
                input.addEventListener('input', function() {
                    validatePasswordMatch(this);
                });
            }
        });
    }

    // التحقق من المبالغ المالية
    const amountInputs = document.querySelectorAll('input[type="number"]');
    if (amountInputs && amountInputs.length > 0) {
        amountInputs.forEach(function(input) {
            if (input) {
                input.addEventListener('input', function() {
                    validateAmount(this);
                });
            }
        });
    }
}

// التحقق من رقم الهاتف المصري
function validateEgyptianPhone(input) {
    const phoneRegex = /^01[0-9]{9}$/;
    const isValid = phoneRegex.test(input.value);
    
    if (input.value && !isValid) {
        input.classList.add('is-invalid');
        showFieldError(input, 'رقم الهاتف يجب أن يكون 11 رقم ويبدأ بـ 01');
    } else {
        input.classList.remove('is-invalid');
        hideFieldError(input);
    }
    
    return isValid;
}

// التحقق من تطابق كلمات المرور
function validatePasswordMatch(confirmInput) {
    const passwordInput = document.querySelector('input[name="password"], input[name="new_password"]');
    if (!passwordInput) return true;
    
    const isMatch = passwordInput.value === confirmInput.value;
    
    if (confirmInput.value && !isMatch) {
        confirmInput.classList.add('is-invalid');
        showFieldError(confirmInput, 'كلمة المرور غير متطابقة');
    } else {
        confirmInput.classList.remove('is-invalid');
        hideFieldError(confirmInput);
    }
    
    return isMatch;
}

// التحقق من المبالغ المالية
function validateAmount(input) {
    const value = parseFloat(input.value);
    const min = parseFloat(input.getAttribute('min')) || 0;
    const max = parseFloat(input.getAttribute('max')) || Infinity;
    
    if (input.value && (isNaN(value) || value < min || value > max)) {
        input.classList.add('is-invalid');
        if (value < min) {
            showFieldError(input, `الحد الأدنى هو ${min}`);
        } else if (value > max) {
            showFieldError(input, `الحد الأقصى هو ${max}`);
        } else {
            showFieldError(input, 'يرجى إدخال مبلغ صحيح');
        }
    } else {
        input.classList.remove('is-invalid');
        hideFieldError(input);
    }
}

// إظهار خطأ الحقل
function showFieldError(input, message) {
    hideFieldError(input); // إزالة الخطأ السابق
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    
    input.parentNode.appendChild(errorDiv);
}

// إخفاء خطأ الحقل
function hideFieldError(input) {
    const existingError = input.parentNode.querySelector('.invalid-feedback');
    if (existingError) {
        existingError.remove();
    }
}

// تهيئة التلميحات
function initializeTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// تهيئة أزرار النسخ
function initializeCopyButtons() {
    // نسخ كود الدعوة
    window.copyInviteCode = function() {
        const codeElement = document.querySelector('.invite-code');
        if (codeElement) {
            copyToClipboard(codeElement.textContent.trim());
        }
    };

    // نسخ رقم الدفع
    window.copyToClipboard = function(text) {
        if (navigator.clipboard && window.isSecureContext) {
            navigator.clipboard.writeText(text).then(function() {
                showNotification('تم النسخ بنجاح!', 'success');
            }).catch(function() {
                fallbackCopyToClipboard(text);
            });
        } else {
            fallbackCopyToClipboard(text);
        }
    };

    // نسخ احتياطي للمتصفحات القديمة
    function fallbackCopyToClipboard(text) {
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        
        try {
            document.execCommand('copy');
            showNotification('تم النسخ بنجاح!', 'success');
        } catch (err) {
            showNotification('فشل في النسخ', 'error');
        }
        
        document.body.removeChild(textArea);
    }
}

// تهيئة النافذة الترحيبية
function initializeWelcomeModal() {
    const welcomeModal = document.getElementById('welcomeModal');
    if (welcomeModal) {
        // إظهار النافذة تلقائياً إذا كانت متاحة في DOM
        setTimeout(function() {
            const modal = new bootstrap.Modal(welcomeModal);
            modal.show();
        }, 1000); // تأخير قصير للتأكد من تحميل الصفحة
    }

    // وظيفة إخفاء النافذة الترحيبية
    window.hideWelcomeModal = function() {
        const welcomeModal = document.getElementById('welcomeModal');
        if (welcomeModal) {
            // إخفاء النافذة فوراً
            const modal = bootstrap.Modal.getInstance(welcomeModal) || new bootstrap.Modal(welcomeModal);
            modal.hide();
            
            // حفظ حالة الإخفاء في الخادم
            fetch('/dismiss_welcome', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({})
            }).then(response => {
                if (response.ok) {
                    console.log('تم إخفاء رسالة الترحيب');
                }
            }).catch(error => {
                console.error('خطأ في إخفاء رسالة الترحيب:', error);
            });
            
            // حفظ حالة الإخفاء محلياً كنسخ احتياطي
            sessionStorage.setItem('welcome_seen', 'true');
            
            // إزالة معامل welcome من الرابط
            const url = new URL(window.location);
            url.searchParams.delete('welcome');
            window.history.replaceState({}, '', url);
            
            // إخفاء العنصر تماماً من DOM
            setTimeout(function() {
                if (welcomeModal.parentNode) {
                    welcomeModal.style.display = 'none';
                    welcomeModal.remove();
                }
            }, 500);
        }
    };
}

// إظهار الإشعارات
function showNotification(message, type = 'info') {
    // إنشاء عنصر الإشعار
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show notification-alert`;
    alertDiv.style.position = 'fixed';
    alertDiv.style.top = '20px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.style.minWidth = '300px';
    alertDiv.style.boxShadow = '0 4px 12px rgba(0,0,0,0.3)';
    
    const icon = getIconForType(type);
    alertDiv.innerHTML = `
        <i class="fas fa-${icon} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // إزالة الإشعار تلقائياً بعد 5 ثوانٍ
    setTimeout(function() {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// الحصول على أيقونة حسب نوع الإشعار
function getIconForType(type) {
    const icons = {
        'success': 'check-circle',
        'error': 'exclamation-triangle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle',
        'danger': 'exclamation-triangle'
    };
    return icons[type] || 'info-circle';
}

// تهيئة الإشعارات
function initializeNotifications() {
    // محاكاة الإشعارات (يمكن تطويرها لاحقاً مع WebSocket)
    updateNotificationCount();
    loadNotifications();
}

// تحديث عدد الإشعارات
function updateNotificationCount() {
    const countElement = document.getElementById('notification-count');
    if (countElement) {
        // يمكن جلب العدد الفعلي من الخادم
        const count = getNotificationCount();
        countElement.textContent = count;
    }
}

// الحصول على عدد الإشعارات
function getNotificationCount() {
    // يمكن تطوير هذه الوظيفة لجلب العدد من الخادم
    return Math.floor(Math.random() * 5);
}

// تحميل الإشعارات
function loadNotifications() {
    const container = document.getElementById('notifications-container');
    if (container) {
        // يمكن تطوير هذه الوظيفة لجلب الإشعارات من الخادم
        const notifications = getSampleNotifications();
        displayNotifications(notifications, container);
    }
}

// إشعارات تجريبية
function getSampleNotifications() {
    return [
        {
            id: 1,
            message: 'مرحباً بك في منصة الاستثمار',
            time: 'منذ 5 دقائق',
            type: 'welcome'
        },
        {
            id: 2,
            message: 'تم إضافة مكافأة ترحيبية 100 جنيه',
            time: 'منذ 10 دقائق',
            type: 'bonus'
        }
    ];
}

// عرض الإشعارات
function displayNotifications(notifications, container) {
    if (notifications.length === 0) {
        container.innerHTML = '<div class="text-center py-3 text-muted">لا توجد إشعارات جديدة</div>';
        return;
    }

    let html = '';
    notifications.forEach(function(notification) {
        html += `
            <div class="notification-item p-3 border-bottom">
                <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <p class="mb-1">${notification.message}</p>
                        <small class="text-muted">${notification.time}</small>
                    </div>
                    <span class="badge bg-primary">جديد</span>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// تهيئة المعاملات المباشرة
function initializeLiveTransactions() {
    const container = document.getElementById('live-transactions');
    if (container) {
        loadLiveTransactions();
        // تحديث المعاملات كل 30 ثانية
        setInterval(loadLiveTransactions, 30000);
    }
}

// تحميل المعاملات المباشرة
function loadLiveTransactions() {
    const container = document.getElementById('live-transactions');
    if (!container) return;
    
    // محاكاة معاملات مباشرة
    const transactions = generateLiveTransactions();
    displayLiveTransactions(transactions, container);
}

// توليد معاملات مباشرة تجريبية
function generateLiveTransactions() {
    const types = ['إيداع', 'سحب', 'شراء منتج', 'دخل يومي'];
    const amounts = [300, 600, 900, 1200, 60, 90, 120];
    const phones = ['01012****345', '01123****789', '01234****567'];
    
    const transactions = [];
    for (let i = 0; i < 5; i++) {
        transactions.push({
            type: types[Math.floor(Math.random() * types.length)],
            amount: amounts[Math.floor(Math.random() * amounts.length)],
            phone: phones[Math.floor(Math.random() * phones.length)],
            time: getRandomTime()
        });
    }
    
    return transactions;
}

// الحصول على وقت عشوائي
function getRandomTime() {
    const now = new Date();
    const minutes = Math.floor(Math.random() * 60);
    const time = new Date(now.getTime() - minutes * 60000);
    return `منذ ${minutes} دقيقة`;
}

// عرض المعاملات المباشرة
function displayLiveTransactions(transactions, container) {
    let html = '';
    transactions.forEach(function(transaction, index) {
        const delay = index * 100; // تأخير لإضافة تأثير متدرج
        html += `
            <div class="live-transaction-item p-2 mb-2 rounded bg-light" style="animation-delay: ${delay}ms">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <small class="fw-bold text-success">${transaction.type}</small>
                        <div class="text-muted small">${transaction.phone}</div>
                    </div>
                    <div class="text-left">
                        <div class="fw-bold text-primary">${transaction.amount} جنيه</div>
                        <small class="text-muted">${transaction.time}</small>
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// تهيئة تحديث التوازن
function initializeBalanceUpdates() {
    // تحديث الأرصدة كل دقيقة (اختياري)
    setInterval(function() {
        updateUserBalance();
    }, 60000);
}

// تحديث رصيد المستخدم
function updateUserBalance() {
    // يمكن تطوير هذه الوظيفة لجلب الرصيد المحدث من الخادم
    console.log('تحديث الرصيد...');
}

// تهيئة التحقق من حالة الطلبات
function initializeOrderStatusCheck() {
    // فحص حالة الطلبات كل 5 دقائق
    setInterval(function() {
        checkOrderStatus();
    }, 300000);
}

// فحص حالة الطلبات
function checkOrderStatus() {
    const countdownTimers = document.querySelectorAll('[data-countdown]');
    countdownTimers.forEach(function(timer) {
        const endTime = new Date(timer.getAttribute('data-countdown')).getTime();
        const now = new Date().getTime();
        
        if (now >= endTime) {
            // إشعار بانتهاء العد التنازلي
            showNotification('انتهى العد التنازلي لأحد طلباتك! أعد تحميل الصفحة', 'info');
        }
    });
}

// تهيئة التفاعلات المتقدمة
function initializeAdvancedInteractions() {
    // تأثيرات الهوفر للبطاقات
    const cards = document.querySelectorAll('.card');
    if (cards && cards.length > 0) {
        cards.forEach(function(card) {
            if (card) {
                card.addEventListener('mouseenter', function() {
                    this.style.transform = 'translateY(-5px)';
                });
                
                card.addEventListener('mouseleave', function() {
                    this.style.transform = 'translateY(0)';
                });
            }
        });
    }

    // تأثيرات النقر للأزرار
    const buttons = document.querySelectorAll('.btn');
    if (buttons && buttons.length > 0) {
        buttons.forEach(function(button) {
            if (button) {
                button.addEventListener('click', function(e) {
                    // تأثير موجة عند النقر
                    const ripple = document.createElement('span');
                    ripple.className = 'ripple';
                    if (this.appendChild && ripple) {
                        this.appendChild(ripple);
                        
                        setTimeout(function() {
                            if (ripple && ripple.remove) {
                                ripple.remove();
                            }
                        }, 600);
                    }
                });
            }
        });
    }
}

// وظائف مساعدة للتنسيق
function formatCurrency(amount) {
    return new Intl.NumberFormat('ar-EG', {
        style: 'currency',
        currency: 'EGP'
    }).format(amount);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('ar-EG', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    }).format(date);
}

function formatPhoneNumber(phone) {
    if (phone.length >= 8) {
        return phone.substring(0, 3) + '****' + phone.substring(phone.length - 4);
    }
    return phone;
}

// تهيئة التحميل الكسول للصور
function initializeLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver(function(entries, observer) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(function(img) {
        imageObserver.observe(img);
    });
}

// تهيئة وضع الظلام (اختياري)
function initializeDarkMode() {
    const darkModeToggle = document.getElementById('darkModeToggle');
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            const isDark = document.body.classList.contains('dark-mode');
            localStorage.setItem('darkMode', isDark);
        });

        // تطبيق الوضع المحفوظ
        const savedMode = localStorage.getItem('darkMode');
        if (savedMode === 'true') {
            document.body.classList.add('dark-mode');
        }
    }
}

// تهيئة الإعدادات المحلية
function initializeLocalSettings() {
    // تطبيق اللغة المحفوظة
    const savedLanguage = localStorage.getItem('language') || 'ar';
    document.documentElement.lang = savedLanguage;
    document.documentElement.dir = savedLanguage === 'ar' ? 'rtl' : 'ltr';
}

// معالج الأخطاء العام
window.addEventListener('error', function(e) {
    console.error('خطأ في JavaScript:', e.error);
    showNotification('حدث خطأ غير متوقع', 'error');
});

// معالج الشبكة
window.addEventListener('online', function() {
    showNotification('تم استعادة الاتصال', 'success');
});

window.addEventListener('offline', function() {
    showNotification('فقدان الاتصال بالإنترنت', 'warning');
});

// دالة تنسيق العملة
function formatCurrency(amount) {
    return new Intl.NumberFormat('ar-EG', {
        style: 'currency',
        currency: 'EGP'
    }).format(amount);
}

// دالة تنسيق التاريخ
function formatDate(dateStr) {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    return date.toLocaleDateString('ar-EG');
}

// دالة تنسيق رقم الهاتف
function formatPhoneNumber(phone) {
    if (!phone) return '';
    return phone.replace(/(\d{3})(\d{4})(\d{4})/, '$1-$2-$3');
}

// تصدير الوظائف للاستخدام العام
window.InvestmentPlatform = {
    showNotification: showNotification,
    copyToClipboard: window.copyToClipboard,
    formatCurrency: formatCurrency,
    formatDate: formatDate,
    formatPhoneNumber: formatPhoneNumber
};
