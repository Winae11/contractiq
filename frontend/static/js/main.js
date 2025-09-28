/**
 * ContractIQ - Main JavaScript File
 * Handles UI interactions, file uploads, and AJAX requests
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize file upload
    initializeFileUpload();
    
    // Initialize assessment functions
    initializeAssessment();
    
    // Initialize navigation
    initializeNavigation();
    
    // Auto-dismiss alerts
    autoDismissAlerts();
});

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize file upload with drag and drop
 */
function initializeFileUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const uploadForm = document.getElementById('upload-form');
    const progressContainer = document.getElementById('upload-progress');
    const progressBar = document.getElementById('progress-bar');

    if (!uploadArea || !fileInput) return;

    // Click to select file (only if no file selected)
    uploadArea.addEventListener('click', function(e) {
        // Don't trigger file dialog if clicking on any button
        if (e.target.tagName === 'BUTTON' || e.target.closest('button')) {
            return;
        }
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', function(e) {
        if (e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });

    // Drag and drop events
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        uploadArea.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelection(files[0]);
        }
    });

    // Handle upload button clicks
    document.addEventListener('click', function(e) {
        if (e.target.matches('#upload-btn') || e.target.closest('#upload-btn')) {
            e.preventDefault();
            e.stopPropagation();
            submitFileUpload();
        }
    });

    /**
     * Handle file selection
     */
    function handleFileSelection(file) {
        const maxSize = 16 * 1024 * 1024; // 16MB
        const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
        
        // Validate file size
        if (file.size > maxSize) {
            showAlert('File size exceeds 16MB limit. Please select a smaller file.', 'danger');
            fileInput.value = '';
            return;
        }
        
        // Validate file type
        if (!allowedTypes.includes(file.type) && !file.name.match(/\.(pdf|docx|txt)$/i)) {
            showAlert('Invalid file type. Please select a PDF, DOCX, or TXT file.', 'danger');
            fileInput.value = '';
            return;
        }
        
        // Update UI
        updateUploadArea(file);
    }

    /**
     * Update upload area with file info
     */
    function updateUploadArea(file) {
        const fileSize = (file.size / 1024 / 1024).toFixed(2);
        const fileIcon = getFileIcon(file.name);
        
        uploadArea.innerHTML = `
            <div class="text-center">
                <i class="${fileIcon} fa-3x text-success mb-3"></i>
                <h5 class="mb-2 text-success">File Selected</h5>
                <p class="fw-bold mb-2">${file.name}</p>
                <p class="text-muted mb-3">${fileSize} MB</p>
                <button type="button" class="btn btn-outline-secondary" onclick="resetUploadArea()">
                    Choose Different File
                </button>
            </div>
        `;
        uploadArea.classList.add('file-selected');
        
        // Show upload button outside the box
        showUploadButton();
    }

    /**
     * Submit file upload
     */
    function submitFileUpload() {
        if (!fileInput.files[0]) {
            showAlert('Please select a file to upload.', 'warning');
            return;
        }

        console.log('Submitting file:', fileInput.files[0].name);
        showUploadProgress();

        // Submit the form directly
        const form = document.getElementById('upload-form');
        form.submit();
    }

    /**
     * Show upload progress
     */
    function showUploadProgress() {
        if (progressContainer) {
            progressContainer.classList.remove('d-none');
            simulateProgress();
        }
        
        // Disable form
        const submitBtn = uploadArea.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Uploading...';
        }
    }

    /**
     * Hide upload progress
     */
    function hideUploadProgress() {
        if (progressContainer) {
            progressContainer.classList.add('d-none');
            if (progressBar) progressBar.style.width = '0%';
        }
        
        // Re-enable form
        const submitBtn = uploadArea.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fas fa-upload me-2"></i>Upload Contract';
        }
    }

    /**
     * Simulate progress bar
     */
    function simulateProgress() {
        if (!progressBar) return;
        
        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            
            progressBar.style.width = progress + '%';
            
            if (progress >= 90) {
                clearInterval(interval);
            }
        }, 200);
    }
}

/**
 * Show upload button outside the upload area
 */
function showUploadButton() {
    let uploadBtnContainer = document.getElementById('upload-btn-container');
    if (!uploadBtnContainer) {
        uploadBtnContainer = document.createElement('div');
        uploadBtnContainer.id = 'upload-btn-container';
        uploadBtnContainer.className = 'text-center mt-4';
        const uploadArea = document.getElementById('upload-area');
        uploadArea.parentNode.insertBefore(uploadBtnContainer, uploadArea.nextSibling);
    }
    
    uploadBtnContainer.innerHTML = `
        <button type="button" id="upload-btn" class="btn btn-primary btn-lg">
            <i class="fas fa-upload me-2"></i>Upload Contract
        </button>
    `;
}

/**
 * Reset upload area to initial state
 */
function resetUploadArea() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const uploadBtnContainer = document.getElementById('upload-btn-container');
    
    if (fileInput) fileInput.value = '';
    
    if (uploadArea) {
        uploadArea.classList.remove('file-selected', 'drag-over');
        uploadArea.innerHTML = `
            <div class="text-center">
                <i class="fas fa-cloud-upload-alt fa-4x text-primary mb-3"></i>
                <h4 class="mb-3">Upload Contract</h4>
                <p class="text-muted mb-3">
                    Drag and drop your contract file here, or click to browse
                </p>
                <p class="small text-muted">
                    <i class="fas fa-info-circle me-1"></i>
                    Supported formats: PDF, DOCX, TXT (Max 16MB)
                </p>
            </div>
        `;
    }
    
    // Hide upload button
    if (uploadBtnContainer) {
        uploadBtnContainer.remove();
    }
}

/**
 * Show duplicate file dialog
 */
function showDuplicateDialog(data) {
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.innerHTML = `
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">
                        <i class="fas fa-exclamation-triangle text-warning me-2"></i>
                        Duplicate File Found
                    </h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <p>A contract with the filename <strong>"${data.existing_contract.filename}"</strong> already exists.</p>
                    <p>What would you like to do?</p>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                    <button type="button" class="btn btn-warning" onclick="replaceExistingFile()">Replace Existing</button>
                    <button type="button" class="btn btn-primary" onclick="viewExistingContract(${data.existing_contract.id})">View Existing</button>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    const modalInstance = new bootstrap.Modal(modal);
    modalInstance.show();
    
    modal.addEventListener('hidden.bs.modal', function() {
        document.body.removeChild(modal);
    });
}

/**
 * Replace existing file
 */
function replaceExistingFile() {
    const fileInput = document.getElementById('file-input');
    if (!fileInput.files[0]) return;

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    formData.append('replace_existing', 'true');

    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        if (response.redirected) {
            window.location.href = response.url;
        }
    })
    .catch(error => {
        showAlert('Failed to replace file. Please try again.', 'danger');
        console.error('Replace error:', error);
    });
}

/**
 * View existing contract
 */
function viewExistingContract(contractId) {
    window.location.href = `/analysis/${contractId}`;
}

/**
 * Initialize assessment functions
 */
function initializeAssessment() {
    // Auto-assess button
    const autoAssessBtn = document.getElementById('auto-assess-btn');
    if (autoAssessBtn) {
        autoAssessBtn.addEventListener('click', function() {
            const contractId = this.dataset.contractId;
            triggerAssessment(contractId);
        });
    }

    // Manual assess buttons in dashboard
    document.querySelectorAll('.assess-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const contractId = this.dataset.contractId;
            triggerAssessment(contractId);
        });
    });
}

/**
 * Trigger contract assessment
 */
function triggerAssessment(contractId) {
    const btn = document.querySelector(`[data-contract-id="${contractId}"]`);
    if (!btn) return;

    // Update button state
    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Assessing...';

    // Make AJAX request
    fetch(`/api/assess/${contractId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAlert('Assessment completed successfully!', 'success');
            // Redirect to analysis page
            setTimeout(() => {
                window.location.href = `/analysis/${contractId}`;
            }, 1500);
        } else {
            throw new Error(data.message || 'Assessment failed');
        }
    })
    .catch(error => {
        showAlert('Assessment failed. Please try again.', 'danger');
        console.error('Assessment error:', error);
        
        // Restore button
        btn.disabled = false;
        btn.innerHTML = originalText;
    });
}

/**
 * Initialize navigation
 */
function initializeNavigation() {
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Active navigation state
    updateActiveNavigation();
}

/**
 * Update active navigation state
 */
function updateActiveNavigation() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href === currentPath || (currentPath.includes(href) && href !== '/')) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

/**
 * Auto-dismiss alerts after 5 seconds
 */
function autoDismissAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });
}

/**
 * Show custom alert
 */
function showAlert(message, type = 'info', permanent = false) {
    const alertsContainer = document.querySelector('.container .alert') ? 
        document.querySelector('.container .alert').parentNode : 
        document.querySelector('.container') || document.body;

    const alertEl = document.createElement('div');
    alertEl.className = `alert alert-${type} alert-dismissible fade show ${permanent ? 'alert-permanent' : ''}`;
    alertEl.setAttribute('role', 'alert');
    
    const icon = getAlertIcon(type);
    alertEl.innerHTML = `
        <i class="${icon} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    // Insert at the top
    alertsContainer.insertBefore(alertEl, alertsContainer.firstChild);

    // Auto-dismiss if not permanent
    if (!permanent) {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
            if (bsAlert) bsAlert.close();
        }, 5000);
    }
}

/**
 * Get file icon based on filename
 */
function getFileIcon(filename) {
    const extension = filename.split('.').pop().toLowerCase();
    switch (extension) {
        case 'pdf':
            return 'fas fa-file-pdf';
        case 'docx':
        case 'doc':
            return 'fas fa-file-word';
        case 'txt':
            return 'fas fa-file-alt';
        default:
            return 'fas fa-file';
    }
}

/**
 * Get alert icon based on type
 */
function getAlertIcon(type) {
    switch (type) {
        case 'success':
            return 'fas fa-check-circle';
        case 'danger':
        case 'error':
            return 'fas fa-exclamation-triangle';
        case 'warning':
            return 'fas fa-exclamation-circle';
        case 'info':
            return 'fas fa-info-circle';
        default:
            return 'fas fa-info-circle';
    }
}

/**
 * Format file size in human readable format
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy to clipboard.', 'danger');
    });
}

/**
 * Confirm action with modal
 */
function confirmAction(title, message, confirmText = 'Confirm', confirmClass = 'btn-primary') {
    return new Promise((resolve) => {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${message}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn ${confirmClass}" id="confirm-action">${confirmText}</button>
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
}

/**
 * Test clause functionality
 */
function testClause() {
    const textarea = document.getElementById('clause-text');
    const resultContainer = document.getElementById('test-result');
    const testBtn = document.getElementById('test-btn');
    
    if (!textarea || !textarea.value.trim()) {
        showAlert('Please enter a clause to test.', 'warning');
        return;
    }
    
    const originalBtnText = testBtn.innerHTML;
    testBtn.disabled = true;
    testBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Testing...';
    
    fetch('/test', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `clause=${encodeURIComponent(textarea.value)}`
    })
    .then(response => response.text())
    .then(html => {
        // Parse the HTML to extract the result
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, 'text/html');
        const result = doc.querySelector('#test-result');
        
        if (result && resultContainer) {
            resultContainer.innerHTML = result.innerHTML;
            resultContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
    })
    .catch(error => {
        showAlert('Test failed. Please try again.', 'danger');
        console.error('Test error:', error);
    })
    .finally(() => {
        testBtn.disabled = false;
        testBtn.innerHTML = originalBtnText;
    });
}

/**
 * Use sample clause
 */
function useSampleClause(clause) {
    const textarea = document.getElementById('clause-text');
    if (textarea) {
        textarea.value = clause;
        textarea.focus();
    }
}

// Global functions for HTML onclick handlers
window.resetUploadArea = resetUploadArea;
window.replaceExistingFile = replaceExistingFile;
window.viewExistingContract = viewExistingContract;
window.triggerAssessment = triggerAssessment;
window.testClause = testClause;
window.useSampleClause = useSampleClause;
window.copyToClipboard = copyToClipboard;
window.confirmAction = confirmAction;