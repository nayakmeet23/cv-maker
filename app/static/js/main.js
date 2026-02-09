/**
 * CV Maker Platform - Main JavaScript
 * Handles API interactions, form validation, and UI enhancements
 */

// API Base URL
const API_BASE = '/api/v1';

/**
 * Utility: Make API requests with proper error handling
 */
const api = {
    /**
     * Generic API request handler
     */
    async apiRequest(endpoint, method = 'GET', data = null) {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
            },
        };

        // Add Authorization header if user is authenticated
        if (typeof auth !== 'undefined' && auth.getToken) {
            const token = auth.getToken();
            if (token) {
                options.headers['Authorization'] = `Bearer ${token}`;
            }
        }

        if (data && method !== 'GET') { // Added condition for GET method not having body
            options.body = JSON.stringify(data);
        }

        try {
            // Prepend API_BASE only if endpoint doesn't already start with /api/v1
            const url = endpoint.startsWith('/api/v1') ? endpoint : `${API_BASE}${endpoint}`;
            const response = await fetch(url, options);

            if (!response.ok) {
                // Attempt to parse error message from response body if available
                let errorDetail = `HTTP ${response.status}: ${response.statusText}`;
                try {
                    const errorBody = await response.json();
                    if (errorBody && errorBody.error) {
                        errorDetail = errorBody.error;
                    } else if (errorBody && errorBody.message) {
                        errorDetail = errorBody.message;
                    }
                } catch (parseError) {
                    // Ignore if response body is not JSON
                }
                throw new Error(errorDetail);
            }

            const result = await response.json();

            // Return the full response (backend returns {success, data, message, error})
            return result;
        } catch (error) {
            console.error(`API ${method} ${endpoint} error:`, error);
            // Show notification for API errors
            showNotification(error.message, 'error');
            return {
                success: false,
                error: error.message,
                data: null
            };
        }
    },

    // Convenience methods
    get(endpoint) {
        return this.apiRequest(endpoint, 'GET');
    },

    post(endpoint, data) {
        return this.apiRequest(endpoint, 'POST', data);
    },

    put(endpoint, data) {
        return this.apiRequest(endpoint, 'PUT', data);
    },

    delete(endpoint) {
        return this.apiRequest(endpoint, 'DELETE');
    },

    patch(endpoint, data) {
        return this.apiRequest(endpoint, 'PATCH', data);
    },
};

/**
 * Show notification to user
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        background: ${type === 'error' ? 'var(--error)' : type === 'success' ? 'var(--success)' : 'var(--info)'};
        color: white;
        font-weight: 500;
        box-shadow: var(--shadow-lg);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;

    document.body.appendChild(notification);

    // Remove after 4 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 4000);
}

// Add animations to CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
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
            transform: translateX(400px);
            opacity: 0;
        }
    }
    
    /* Smooth hover effects for interactive elements */
    .card, .btn, .nav-link {
        will-change: transform;
    }
    
    /* Loading state */
    .loading {
        pointer-events: none;
        opacity: 0.6;
        position: relative;
    }
    
    .loading::after {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 20px;
        height: 20px;
        margin: -10px 0 0 -10px;
        border: 2px solid var(--primary-600);
        border-top-color: transparent;
        border-radius: 50%;
        animation: spin 0.6s linear infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);

/**
 * Form validation helper
 */
function validateForm(formElement) {
    const inputs = formElement.querySelectorAll('input[required], textarea[required], select[required]');
    let isValid = true;

    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = 'var(--error)';
            isValid = false;
        } else {
            input.style.borderColor = '';
        }
    });

    return isValid;
}

/**
 * Initialize page
 */
document.addEventListener('DOMContentLoaded', () => {
    console.log('✅ CV Maker Platform loaded');

    // Add active class to current nav link
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.style.color = 'var(--primary-600)';
            link.style.background = 'var(--primary-50)';
        }
    });

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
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
});

// Export functions for use in other scripts
window.cvMaker = {
    api,
    showNotification,
    validateForm
};

// Create alias for case compatibility (CVMaker = cvMaker)
window.CVMaker = window.cvMaker;
