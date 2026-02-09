/**
 * Authentication Management - Token storage and API utilities
 */

// Token Management
function getToken() {
    return localStorage.getItem('access_token');
}

function setToken(token) {
    localStorage.setItem('access_token', token);
}

function removeToken() {
    localStorage.removeItem('access_token');
}

function isAuthenticated() {
    return getToken() !== null;
}

// Get current user from API
async function getCurrentUser() {
    const token = getToken();
    if (!token) return null;

    try {
        const response = await fetch('/api/v1/auth/me', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (!response.ok) {
            // Token is invalid or expired
            removeToken();
            return null;
        }

        const data = await response.json();
        return data.success ? data.data : null;
    } catch (error) {
        console.error('Failed to get current user:', error);
        return null;
    }
}

// Logout
function logout() {
    removeToken();
    window.location.href = '/';
}

// Route Protection - redirect to login if not authenticated
function requireAuth() {
    if (!isAuthenticated()) {
        // Store the current URL to redirect back after login
        localStorage.setItem('redirect_after_login', window.location.pathname);
        window.location.href = '/login';
    }
}

// Redirect if already authenticated (for login/signup pages)
function redirectIfAuthenticated() {
    if (isAuthenticated()) {
        const redirectTo = localStorage.getItem('redirect_after_login') || '/dashboard';
        localStorage.removeItem('redirect_after_login');
        window.location.href = redirectTo;
    }
}

// Update navigation based on authentication state
async function updateNavigation() {
    const authNav = document.getElementById('auth-nav');
    if (!authNav) return;

    if (isAuthenticated()) {
        const user = await getCurrentUser();
        if (user) {
            authNav.innerHTML = `
                <div class="user-menu">
                    <span class="user-name">${user.full_name}</span>
                    <button onclick="logout()" class="btn btn-secondary btn-sm">Logout</button>
                </div>
            `;
        } else {
            // Token is invalid
            authNav.innerHTML = `
                <a href="/login" class="btn btn-secondary btn-sm">Login</a>
                <a href="/signup" class="btn btn-primary btn-sm">Sign Up</a>
            `;
        }
    } else {
        authNav.innerHTML = `
            <a href="/login" class="btn btn-secondary btn-sm">Login</a>
            <a href="/signup" class="btn btn-primary btn-sm">Sign Up</a>
        `;
    }
}

// Create authenticated fetch wrapper
function authFetch(url, options = {}) {
    const token = getToken();
    if (!token) {
        throw new Error('No authentication token found');
    }

    const authOptions = {
        ...options,
        headers: {
            ...options.headers,
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    };

    return fetch(url, authOptions);
}

// Initialize auth on page load
document.addEventListener('DOMContentLoaded', () => {
    updateNavigation();
});

// Export auth object for use in other scripts
window.auth = {
    getToken,
    setToken,
    removeToken,
    isAuthenticated,
    getCurrentUser,
    logout,
    requireAuth,
    redirectIfAuthenticated,
    updateNavigation,
    authFetch
};
