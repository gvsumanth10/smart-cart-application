const API_BASE_URL = 'http://127.0.0.1:8000/api/v1'; // Your backend URL

async function fetchAPI(endpoint, options = {}) {
    const token = localStorage.getItem('accessToken');
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers,
    };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers,
    });

    // --- UPDATED: GLOBAL AUTHENTICATION ERROR HANDLING ---
    if (response.status === 401) {
        // If we get an "Unauthorized" error, the session is invalid.
        // Clear both the token and the user's cart.
        localStorage.removeItem('accessToken');
        localStorage.removeItem('cart'); // <<<<<<< ADD THIS LINE

        // Force a re-login.
        window.location.href = 'login.html';
        
        // Stop the current function from proceeding.
        throw new Error('Your session has expired. Please log in again.');
    }
    
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'An API error occurred');
    }

    return data;
}