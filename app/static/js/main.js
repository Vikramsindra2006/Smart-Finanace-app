/**
 * Personal Finance Manager - Main JavaScript
 * Handles UI interactions, form validation, and dynamic content
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // ===== Auto-hide Flash Messages =====
    const flashMessages = document.querySelectorAll('.alert-dismissible');
    flashMessages.forEach(function(alert) {
        setTimeout(function() {
            const closeButton = alert.querySelector('.btn-close');
            if (closeButton) {
                closeButton.click();
            }
        }, 5000); // Auto-dismiss after 5 seconds
    });
    
    // ===== Confirm Delete Actions =====
    const deleteForms = document.querySelectorAll('form[action*="delete"]');
    deleteForms.forEach(function(form) {
        // Skip forms that already have modal confirmation
        if (form.closest('.modal')) return;
        
        form.addEventListener('submit', function(e) {
            if (!confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });
    
    // ===== Transaction Type Toggle Styling =====
    const typeRadios = document.querySelectorAll('input[name="type"]');
    typeRadios.forEach(function(radio) {
        radio.addEventListener('change', function() {
            updateTypeButtonStyles();
        });
    });
    
    function updateTypeButtonStyles() {
        const incomeLabel = document.querySelector('label[for="type-0"]');
        const expenseLabel = document.querySelector('label[for="type-1"]');
        
        if (incomeLabel && expenseLabel) {
            const incomeRadio = document.getElementById('type-0');
            if (incomeRadio && incomeRadio.checked) {
                incomeLabel.classList.add('active');
                expenseLabel.classList.remove('active');
            } else {
                incomeLabel.classList.remove('active');
                expenseLabel.classList.add('active');
            }
        }
    }
    
    // Initialize type button styles
    updateTypeButtonStyles();
    
    // ===== Date Input Defaults =====
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(function(input) {
        if (!input.value) {
            // Set today's date as default for new transaction forms
            if (input.closest('form') && input.closest('form').action.includes('add')) {
                const today = new Date().toISOString().split('T')[0];
                input.value = today;
            }
        }
    });
    
    // ===== Amount Input Formatting =====
    const amountInputs = document.querySelectorAll('input[name="amount"]');
    amountInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            const value = parseFloat(this.value);
            if (!isNaN(value)) {
                this.value = value.toFixed(2);
            }
        });
    });
    
    // ===== Form Validation Enhancement =====
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
    
    // ===== Sidebar Toggle for Mobile =====
    const sidebarToggle = document.querySelector('.navbar-toggler');
    const sidebar = document.getElementById('sidebarMenu');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }
    
    // ===== Smooth Scroll for Anchor Links =====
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
    
    // ===== Tooltip Initialization =====
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    if (typeof bootstrap !== 'undefined') {
        tooltipTriggerList.forEach(function(tooltipTriggerEl) {
            new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // ===== Popover Initialization =====
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    if (typeof bootstrap !== 'undefined') {
        popoverTriggerList.forEach(function(popoverTriggerEl) {
            new bootstrap.Popover(popoverTriggerEl);
        });
    });
    
    // ===== Table Row Click Handler =====
    const tableRows = document.querySelectorAll('.table-hover tbody tr');
    tableRows.forEach(function(row) {
        row.addEventListener('click', function(e) {
            // Don't trigger if clicking on buttons or links
            if (e.target.closest('a') || e.target.closest('button') || e.target.closest('form')) {
                return;
            }
            
            // Find edit link if exists
            const editLink = row.querySelector('a[href*="edit"]');
            if (editLink) {
                window.location.href = editLink.href;
            }
        });
        
        // Add pointer cursor
        row.style.cursor = 'pointer';
    });
    
    // ===== Budget Progress Animation =====
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(function(bar) {
        const width = bar.style.width;
        bar.style.width = '0%';
        setTimeout(function() {
            bar.style.transition = 'width 1s ease-in-out';
            bar.style.width = width;
        }, 100);
    });
    
    // ===== Search Input Focus =====
    const searchInput = document.querySelector('input[type="search"]');
    if (searchInput) {
        // Focus search on '/' key press
        document.addEventListener('keydown', function(e) {
            if (e.key === '/' && document.activeElement.tagName !== 'INPUT') {
                e.preventDefault();
                searchInput.focus();
            }
        });
    }
    
    // ===== Category Filter Dynamic Update =====
    const typeFilter = document.querySelector('select[name="type_filter"]');
    const categoryFilter = document.querySelector('select[name="category_filter"]');
    
    if (typeFilter && categoryFilter) {
        typeFilter.addEventListener('change', function() {
            // Could add AJAX call here to update categories based on type
            // For now, just keep the current behavior
        });
    }
    
    // ===== Print Functionality =====
    const printButtons = document.querySelectorAll('[data-action="print"]');
    printButtons.forEach(function(btn) {
        btn.addEventListener('click', function() {
            window.print();
        });
    });
    
    // ===== Export Loading State =====
    const exportButtons = document.querySelectorAll('a[href*="export"]');
    exportButtons.forEach(function(btn) {
        btn.addEventListener('click', function() {
            const originalText = btn.innerHTML;
            btn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i>Exporting...';
            btn.classList.add('disabled');
            
            setTimeout(function() {
                btn.innerHTML = originalText;
                btn.classList.remove('disabled');
            }, 2000);
        });
    });
    
    // ===== Dark Mode Toggle (if implemented) =====
    const darkModeToggle = document.getElementById('darkModeToggle');
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            document.documentElement.classList.toggle('dark-mode');
            const isDarkMode = document.documentElement.classList.contains('dark-mode');
            localStorage.setItem('darkMode', isDarkMode);
        });
        
        // Check for saved dark mode preference
        const savedDarkMode = localStorage.getItem('darkMode');
        if (savedDarkMode === 'true') {
            document.documentElement.classList.add('dark-mode');
        }
    }
    
    // ===== Chart Image Loading =====
    const chartImages = document.querySelectorAll('img[src^="data:image"]');
    chartImages.forEach(function(img) {
        img.addEventListener('load', function() {
            this.classList.add('fade-in');
        });
    });
    
    // ===== Form Dirty State Warning =====
    let formDirty = false;
    const formsWithDirtyCheck = document.querySelectorAll('form[method="POST"]');
    
    formsWithDirtyCheck.forEach(function(form) {
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(function(input) {
            input.addEventListener('change', function() {
                formDirty = true;
            });
        });
    });
    
    window.addEventListener('beforeunload', function(e) {
        if (formDirty) {
            e.preventDefault();
            e.returnValue = '';
        }
    });
    
    // Reset dirty state on form submit
    formsWithDirtyCheck.forEach(function(form) {
        form.addEventListener('submit', function() {
            formDirty = false;
        });
    });
    
    // ===== AJAX Helper Function =====
    window.ajaxRequest = function(url, options) {
        return fetch(url, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'Accept': 'application/json'
            },
            ...options
        })
        .then(response => response.json())
        .catch(error => console.error('AJAX Error:', error));
    };
    
    // ===== Number Formatting Helper =====
    window.formatCurrency = function(amount) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(amount);
    };
    
    // ===== Date Formatting Helper =====
    window.formatDate = function(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    };
    
    console.log('Personal Finance Manager - JavaScript Loaded');
});

// ===== Global Functions =====

/**
 * Confirm action with custom message
 */
function confirmAction(message) {
    return confirm(message || 'Are you sure you want to proceed?');
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) return;
    
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show`;
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    toastContainer.appendChild(toast);
    
    setTimeout(function() {
        toast.remove();
    }, 5000);
}

/**
 * Toggle password visibility
 */
function togglePassword(inputId, buttonId) {
    const input = document.getElementById(inputId);
    const button = document.getElementById(buttonId);
    const icon = button.querySelector('i');
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('bi-eye');
        icon.classList.add('bi-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('bi-eye-slash');
        icon.classList.add('bi-eye');
    }
}

/**
 * Update URL parameters without page reload
 */
function updateURLParameter(param, value) {
    const url = new URL(window.location.href);
    if (value) {
        url.searchParams.set(param, value);
    } else {
        url.searchParams.delete(param);
    }
    window.history.pushState({}, '', url);
}