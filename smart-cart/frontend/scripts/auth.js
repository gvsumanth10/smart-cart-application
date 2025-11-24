document.addEventListener('DOMContentLoaded', () => {
    // This logic checks which page is currently loaded and runs the correct function.
    if (document.getElementById('login-form')) {
        handleLoginPage();
    } else if (document.getElementById('profile-form')) {
        handleProfileSetupPage();
    }
    else if (document.querySelector('.profile-container')) {
        handleProfileDisplayPage();
    }
});

function handleLoginPage() {
    // Redirect if already logged in
    if (localStorage.getItem('accessToken')) {
        window.location.href = 'index.html';
        return;
    }

    const loginForm = document.getElementById('login-form');
    const sendOtpBtn = document.getElementById('send-otp-btn');
    const verifyOtpBtn = document.getElementById('verify-otp-btn');
    const mobileStep = document.getElementById('mobile-step');
    const otpStep = document.getElementById('otp-step');
    const mobileInput = document.getElementById('mobile-number');
    const otpInput = document.getElementById('otp-input');
    const errorMessage = document.getElementById('error-message');

    // Handle the "Send OTP" button click
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        sendOtpBtn.textContent = 'Sending...';
        sendOtpBtn.disabled = true;
        errorMessage.textContent = '';
        try {
            await fetchAPI('/auth/send-otp', {
                method: 'POST',
                body: JSON.stringify({ mobile_number: mobileInput.value }),
            });
            // On success, show the OTP input field
            mobileStep.classList.add('hidden');
            otpStep.classList.remove('hidden');
        } catch (error) {
            errorMessage.textContent = error.message;
            sendOtpBtn.textContent = 'Send OTP';
            sendOtpBtn.disabled = false;
        }
    });

    // Handle the "Login" (Verify OTP) button click
    verifyOtpBtn.addEventListener('click', async () => {
        verifyOtpBtn.textContent = 'Verifying...';
        verifyOtpBtn.disabled = true;
        errorMessage.textContent = '';
        try {
            const data = await fetchAPI('/auth/verify-otp', {
                method: 'POST',
                body: JSON.stringify({
                    mobile_number: mobileInput.value,
                    otp_code: otpInput.value,
                }),
            });
            localStorage.setItem('accessToken', data.access_token);
            
            if (data.is_new_user) {
                window.location.href = 'profile-setup.html';
            } else {
                window.location.href = 'index.html';
            }
        } catch (error) {
            errorMessage.textContent = error.message;
            verifyOtpBtn.textContent = 'Login';
            verifyOtpBtn.disabled = false;
        }
    });
}

function handleProfileSetupPage() {
    const profileForm = document.getElementById('profile-form');
    const nameInput = document.getElementById('user-name');
    const addressInput = document.getElementById('user-address');
    const saveBtn = document.getElementById('save-profile-btn');
    const errorMessage = document.getElementById('error-message');

    if (!localStorage.getItem('accessToken')) {
        window.location.href = 'login.html';
        return;
    }

    profileForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        saveBtn.textContent = 'Saving...';
        saveBtn.disabled = true;
        errorMessage.textContent = '';
        try {
            await fetchAPI('/users/me', {
                method: 'PUT',
                body: JSON.stringify({
                    name: nameInput.value,
                    address: addressInput.value,
                }),
            });
            window.location.href = 'index.html';
        } catch (error) {
            errorMessage.textContent = error.message;
            saveBtn.textContent = 'Save & Continue';
            saveBtn.disabled = false;
        }
    });
}

function handleProfileDisplayPage() {
    if (!localStorage.getItem('accessToken')) {
        window.location.href = 'login.html';
        return;
    }

    const nameEl = document.getElementById('profile-name');
    const mobileEl = document.getElementById('profile-mobile');
    const addressEl = document.getElementById('profile-address');
    const logoutBtn = document.getElementById('logout-btn');
    const cartCountEl = document.getElementById('cart-count');

    // Update cart count on page load
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    if (cartCountEl) cartCountEl.textContent = cart.length;

    // Fetch and display user details
    fetchAPI('/users/me')
        .then(user => {
            nameEl.textContent = user.name || 'Not Set';
            mobileEl.textContent = user.mobile_number;
            addressEl.textContent = user.address || 'Not Set';
        })
        .catch(error => {
            console.error('Failed to fetch user profile:', error);
            nameEl.textContent = 'Error';
            mobileEl.textContent = '-';
            addressEl.textContent = '-';
        });

    // Handle logout button click
    logoutBtn.addEventListener('click', () => {
        if (confirm("Are you sure you want to log out?")) {
            localStorage.removeItem('accessToken');
            localStorage.removeItem('cart');
            window.location.href = 'login.html';
        }
    });
}
