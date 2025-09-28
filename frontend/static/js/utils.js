/**
 * ContractIQ - Utility Functions
 * Common JavaScript utilities used across the application
 */

/**
 * API Helper Functions
 */
const API = {
    /**
     * Make a GET request
     */
    get: async function(url) {
        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            return await this.handleResponse(response);
        } catch (error) {
            console.error('API GET Error:', error);
            throw error;
        }
    },

    /**
     * Make a POST request
     */
    post: async function(url, data = null, isFormData = false) {
        try {
            const options = {
                method: 'POST'
            };

            if (isFormData) {
                options.body = data;
            } else {
                options.headers = {
                    'Content-Type': 'application/json'
                };
                options.body = data ? JSON.stringify(data) : null;
            }

            const response = await fetch(url, options);
            return await this.handleResponse(response);
        } catch (error) {
            console.error('API POST Error:', error);
            throw error;
        }
    },

    /**
     * Handle API responses
     */
    handleResponse: async function(response) {
        const contentType = response.headers.get('content-type');
        
        if (contentType && contentType.includes('application/json')) {
            const data = await response.json();
            if (!response.ok) {
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }
            return data;
        } else {
            const text = await response.text();
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return text;
        }
    }
};

/**
 * UI Helper Functions
 */
const UI = {
    /**
     * Show loading state on element
     */
    showLoading: function(element, loadingText = 'Loading...') {
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element) {
            element.dataset.originalText = element.innerHTML;
            element.disabled = true;
            element.innerHTML = `<i class="fas fa-spinner fa-spin me-2"></i>${loadingText}`;
            element.classList.add('loading');
        }
    },

    /**
     * Hide loading state on element
     */
    hideLoading: function(element) {
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element && element.dataset.originalText) {
            element.disabled = false;
            element.innerHTML = element.dataset.originalText;
            element.classList.remove('loading');
            delete element.dataset.originalText;
        }
    },

    /**
     * Show confirmation modal
     */
    confirm: function(options = {}) {
        const defaults = {
            title: 'Confirm Action',
            message: 'Are you sure you want to continue?',
            confirmText: 'Confirm',
            cancelText: 'Cancel',
            confirmClass: 'btn-primary',
            icon: 'fas fa-question-circle'
        };

        const config = { ...defaults, ...options };

        return new Promise((resolve) => {
            const modal = document.createElement('div');
            modal.className = 'modal fade';
            modal.innerHTML = `
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">
                                <i class="${config.icon} me-2"></i>
                                ${config.title}
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <p>${config.message}</p>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                ${config.cancelText}
                            </button>
                            <button type="button" class="btn ${config.confirmClass}" id="confirm-action">
                                ${config.confirmText}
                            </button>
                        </div>
                    </div>
                </div>
            `;

            document.body.appendChild(modal);
            const modalInstance = new bootstrap.Modal(modal);
            modalInstance.show();

            const confirmBtn = modal.querySelector('#confirm-action');
            confirmBtn.addEventListener('click', () => {
                modalInstance.hide();
                resolve(true);
            });

            modal.addEventListener('hidden.bs.modal', function() {
                document.body.removeChild(modal);
                resolve(false);
            });
        });
    },

    /**
     * Show toast notification
     */
    toast: function(message, type = 'info', duration = 5000) {
        // Create toast container if it doesn't exist
        let toastContainer = document.querySelector('.toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            toastContainer.style.zIndex = '9999';
            document.body.appendChild(toastContainer);
        }

        const toastId = 'toast-' + Date.now();
        const iconMap = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            warning: 'fas fa-exclamation-triangle',
            info: 'fas fa-info-circle'
        };

        const colorMap = {
            success: 'text-success',
            error: 'text-danger',
            warning: 'text-warning',
            info: 'text-primary'
        };

        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.id = toastId;
        toast.setAttribute('role', 'alert');
        toast.innerHTML = `
            <div class="toast-header">
                <i class="${iconMap[type]} ${colorMap[type]} me-2"></i>
                <strong class="me-auto">ContractIQ</strong>
                <button type="button" class="btn-close" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        `;

        toastContainer.appendChild(toast);
        
        const bsToast = new bootstrap.Toast(toast, { delay: duration });
        bsToast.show();

        // Remove toast element after it's hidden
        toast.addEventListener('hidden.bs.toast', function() {
            toastContainer.removeChild(toast);
        });
    }
};

/**
 * Form Validation Helpers
 */
const Validation = {
    /**
     * Validate file type
     */
    validateFileType: function(file, allowedTypes = ['pdf', 'docx', 'txt']) {
        const extension = file.name.split('.').pop().toLowerCase();
        return allowedTypes.includes(extension);
    },

    /**
     * Validate file size
     */
    validateFileSize: function(file, maxSizeInMB = 16) {
        const maxSizeInBytes = maxSizeInMB * 1024 * 1024;
        return file.size <= maxSizeInBytes;
    },

    /**
     * Validate text length
     */
    validateTextLength: function(text, minLength = 10, maxLength = null) {
        const length = text.trim().length;
        if (length < minLength) return false;
        if (maxLength && length > maxLength) return false;
        return true;
    },

    /**
     * Show field error
     */
    showFieldError: function(field, message) {
        if (typeof field === 'string') {
            field = document.querySelector(field);
        }

        if (field) {
            field.classList.add('is-invalid');
            
            // Remove existing error message
            const existingError = field.parentNode.querySelector('.invalid-feedback');
            if (existingError) {
                existingError.remove();
            }

            // Add error message
            const errorDiv = document.createElement('div');
            errorDiv.className = 'invalid-feedback';
            errorDiv.textContent = message;
            field.parentNode.appendChild(errorDiv);

            // Remove error after a delay
            setTimeout(() => {
                field.classList.remove('is-invalid');
                if (errorDiv.parentNode) {
                    errorDiv.parentNode.removeChild(errorDiv);
                }
            }, 5000);
        }
    },

    /**
     * Clear field error
     */
    clearFieldError: function(field) {
        if (typeof field === 'string') {
            field = document.querySelector(field);
        }

        if (field) {
            field.classList.remove('is-invalid');
            const errorDiv = field.parentNode.querySelector('.invalid-feedback');
            if (errorDiv) {
                errorDiv.remove();
            }
        }
    }
};

/**
 * Utility Functions
 */
const Utils = {
    /**
     * Format file size
     */
    formatFileSize: function(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    /**
     * Format date
     */
    formatDate: function(dateString) {
        const date = new Date(dateString);
        return date.toLocaleString();
    },

    /**
     * Debounce function
     */
    debounce: function(func, wait, immediate) {
        let timeout;
        return function executedFunction() {
            const context = this;
            const args = arguments;
            const later = function() {
                timeout = null;
                if (!immediate) func.apply(context, args);
            };
            const callNow = immediate && !timeout;
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
            if (callNow) func.apply(context, args);
        };
    },

    /**
     * Throttle function
     */
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    },

    /**
     * Generate UUID
     */
    generateUUID: function() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c == 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    },

    /**
     * Sanitize HTML
     */
    sanitizeHTML: function(str) {
        const temp = document.createElement('div');
        temp.textContent = str;
        return temp.innerHTML;
    },

    /**
     * Copy to clipboard
     */
    copyToClipboard: async function(text) {
        try {
            await navigator.clipboard.writeText(text);
            UI.toast('Copied to clipboard!', 'success');
            return true;
        } catch (err) {
            console.error('Failed to copy to clipboard:', err);
            UI.toast('Failed to copy to clipboard', 'error');
            return false;
        }
    },

    /**
     * Download text as file
     */
    downloadTextFile: function(text, filename) {
        const blob = new Blob([text], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
};

/**
 * Storage helpers (in-memory only for ContractIQ)
 */
const Storage = {
    data: {},

    set: function(key, value) {
        this.data[key] = value;
    },

    get: function(key) {
        return this.data[key] || null;
    },

    remove: function(key) {
        delete this.data[key];
    },

    clear: function() {
        this.data = {};
    }
};

/**
 * Export to global scope
 */
window.ContractIQ = {
    API,
    UI,
    Validation,
    Utils,
    Storage
};

/**
 * Initialize utilities when DOM is ready
 */
document.addEventListener('DOMContentLoaded', function() {
    // Initialize common UI components
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Add global error handler
    window.addEventListener('unhandledrejection', function(event) {
        console.error('Unhandled promise rejection:', event.reason);
        UI.toast('An unexpected error occurred. Please try again.', 'error');
    });

    // Add network error handler
    window.addEventListener('online', function() {
        UI.toast('Connection restored', 'success');
    });

    window.addEventListener('offline', function() {
        UI.toast('Connection lost. Some features may not work.', 'warning');
    });
});