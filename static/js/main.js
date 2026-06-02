/* ==========================================
   SHOPENASE WEB INTERACTIVITY (JS)
   ========================================== */

document.addEventListener("DOMContentLoaded", function() {
    // 1. Initialize Theme Selection (Light/Dark Mode)
    initTheme();

    // 2. Setup theme toggle click listener
    const themeBtn = document.getElementById("theme-toggle-btn");
    if (themeBtn) {
        themeBtn.addEventListener("click", toggleTheme);
    }

    // 3. Initialize any Bootstrap Toasts automatically
    const toastElList = [].slice.call(document.querySelectorAll('.toast'));
    toastElList.map(function(toastEl) {
        return new bootstrap.Toast(toastEl, { delay: 4000 });
    });
});

/* --- Theme Management Functions --- */
function initTheme() {
    const savedTheme = localStorage.getItem("theme");
    
    // If user has a preference saved, load it
    if (savedTheme) {
        setTheme(savedTheme);
    } else {
        // Fallback to system preferences
        const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
        setTheme(prefersDark ? "dark" : "light");
    }
}

function setTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
    
    const themeIcon = document.getElementById("theme-toggle-icon");
    if (themeIcon) {
        if (theme === "dark") {
            themeIcon.className = "bi bi-sun-fill text-warning";
        } else {
            themeIcon.className = "bi bi-moon-stars-fill";
        }
    }
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute("data-theme");
    const newTheme = currentTheme === "dark" ? "light" : "dark";
    setTheme(newTheme);
}


/* --- AJAX E-Commerce Functions --- */

// 1. AJAX Add to Cart Action
function addToCart(buttonElement, productId) {
    showLoading();
    
    // Capture CSRF token from base page cookie
    const csrftoken = getCookie('csrftoken');
    
    const formData = new FormData();
    formData.append('quantity', 1);
    
    fetch(`/cart/add/${productId}/`, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': csrftoken
        }
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        if (data.success) {
            // Update navigation cart badge count
            const cartBadge = document.getElementById('cart-badge');
            if (cartBadge) {
                cartBadge.textContent = data.cart_count;
            }
            
            // Pop success toast
            showToast(data.message, 'success');
            
            // Add subtle scaling micro-animation to cart icon
            const cartIcon = document.querySelector('[title="Shopping Cart"]');
            if (cartIcon) {
                cartIcon.style.transform = 'scale(1.25)';
                setTimeout(() => cartIcon.style.transform = 'scale(1)', 200);
            }
        } else {
            showToast(data.message, 'warning');
        }
    })
    .catch(err => {
        hideLoading();
        showToast("Error adding product. Please login and try again.", "error");
        console.error(err);
    });
}

// 2. AJAX Toggle Wishlist Action
function toggleWishlist(buttonElement, productId, isWishlistPage = false) {
    const isAuth = buttonElement.getAttribute('data-authenticated') === 'true';
    if (!isAuth) {
        showToast("Please sign in to save items to your wishlist.", "warning");
        return;
    }
    
    showLoading();
    
    fetch(`/wishlist/toggle/${productId}/`, {
        method: 'GET',
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        
        // Update header wishlist badge count
        const wishlistBadge = document.getElementById('wishlist-badge');
        
        // Handle removals from Wishlist Page directly (collapsing cards)
        if (isWishlistPage && !data.added) {
            const card = document.getElementById(`wishlist-card-${productId}`) || document.getElementById(`dashboard-wishlist-${productId}`);
            if (card) {
                card.remove();
            }
            // Check if page wishlist card count is 0 to refresh/show empty state
            const remainingCards = document.querySelectorAll('[id^="wishlist-card-"]');
            if (remainingCards.length === 0 && window.location.pathname.includes('/wishlist/')) {
                window.location.reload();
            }
        } else {
            // Toggle icon classes for Catalog Card overlays
            const heartIcon = buttonElement.querySelector('i');
            if (heartIcon) {
                if (data.added) {
                    heartIcon.className = "bi bi-heart-fill text-danger fs-5";
                } else {
                    heartIcon.className = "bi bi-heart fs-5";
                }
            }
        }
        
        // Pop notifications
        showToast(data.message, data.added ? 'success' : 'warning');
        
        // Reload badge count by checking items
        setTimeout(() => {
            window.location.reload();
        }, 1200);
    })
    .catch(err => {
        hideLoading();
        showToast("Something went wrong. Please try again.", "error");
        console.error(err);
    });
}


/* --- Common Utilities --- */

// CSRF Cookie Retrieval Helper
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Global loader controllers
function showLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) spinner.classList.remove('d-none');
}

function hideLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) spinner.classList.add('d-none');
}

// Floating Toast Notification Creator
function showToast(message, type = 'success') {
    // Remove existing toast container first if any to clear overlays
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = "toast-container position-fixed bottom-0 end-0 p-3";
        container.style.zIndex = "1100";
        document.body.appendChild(container);
    }
    
    // Choose theme colors
    let bgClass = "bg-success";
    let iconClass = "bi-check-circle-fill";
    if (type === 'warning') {
        bgClass = "bg-warning";
        iconClass = "bi-exclamation-circle-fill";
    } else if (type === 'error') {
        bgClass = "bg-danger";
        iconClass = "bi-exclamation-triangle-fill";
    }
    
    const toastId = 'toast-' + Math.random().toString(36).substr(2, 9);
    const toastHTML = `
        <div id="${toastId}" class="toast align-items-center text-white border-0 shadow ${bgClass}" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    <i class="bi ${iconClass} me-2"></i>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', toastHTML);
    const toastElement = document.getElementById(toastId);
    const bsToast = new bootstrap.Toast(toastElement, { delay: 3500 });
    bsToast.show();
    
    // Remove from DOM on close
    toastElement.addEventListener('hidden.bs.toast', function () {
        toastElement.remove();
    });
}
