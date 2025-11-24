const orderModal = document.getElementById('order-modal');


document.addEventListener('DOMContentLoaded', () => {
    // 1. Check if the user is logged in
    if (!localStorage.getItem('accessToken')) {
        window.location.href = 'login.html';
        return;
    }
    
    // 2. Get references to all necessary elements
    const cartItemsContainer = document.getElementById('cart-items-container');
    const cartTotalEl = document.getElementById('cart-total');
    const placeOrderBtn = document.getElementById('place-order-btn');
    const searchInput = document.getElementById('product-search-input');
    const searchResultsContainer = document.getElementById('search-results-container');
    const addToCartBtn = document.getElementById('add-to-cart-btn');
    let searchDebounceTimeout;

    
    let cart = [];

    // --- NEW: Handle Traditional Product Search Input ---
    searchInput.addEventListener('input', () => {
        const query = searchInput.value.trim();

        // Clear previous timeout
        clearTimeout(searchDebounceTimeout);

        if (query.length < 2) { // Only search if query is long enough
            searchResultsContainer.innerHTML = '';
            searchResultsContainer.classList.add('hidden');
            return;
        }

        // Debounce: Wait 300ms after user stops typing before searching
        searchDebounceTimeout = setTimeout(async () => {
            try {
                // Call the backend search endpoint
                const results = await fetchAPI(`/products/search/?query=${encodeURIComponent(query)}`);
                displaySearchResults(results);
            } catch (error) {
                console.error("Search failed:", error);
                searchResultsContainer.innerHTML = '<p style="padding: 10px;">Search failed. Please try again.</p>';
                searchResultsContainer.classList.remove('hidden');
            }
        }, 300);
    });

        function displaySearchResults(products) {
    if (!products || products.length === 0) {
        searchResultsContainer.innerHTML = '<p style="padding: 10px;">No products found.</p>';
        searchResultsContainer.classList.remove('hidden');
        return;
    }

    // Clear container before adding new results
    searchResultsContainer.innerHTML = '';

    products.forEach(p => {
        // Create wrapper
        const itemDiv = document.createElement('div');
        itemDiv.className = 'search-result-item';

        // Image
        const img = document.createElement('img');
        img.src = p.image_url || 'placeholder.png';
        img.alt = p.product_name;

        // Details div
        const detailsDiv = document.createElement('div');
        detailsDiv.className = 'search-result-details';

        const nameP = document.createElement('p');
        nameP.className = 'search-result-name';
        nameP.textContent = p.product_name;

        const quantityP = document.createElement('p');
        quantityP.className = 'search-result-quantity';
        quantityP.textContent = p.quantity || '';

        detailsDiv.appendChild(nameP);
        detailsDiv.appendChild(quantityP);

        // Price
        const priceP = document.createElement('p');
        priceP.className = 'search-result-price';
        priceP.textContent = `₹${p.price.toFixed(2)}`;

        // Button
        const addButton = document.createElement('button');
        addButton.className = 'add-to-cart-search-btn';
        addButton.textContent = 'Add';
        addButton.dataset.product = JSON.stringify(p); // ✅ directly assign JSON — no escaping needed

        // Append everything
        itemDiv.appendChild(img);
        itemDiv.appendChild(detailsDiv);
        itemDiv.appendChild(priceP);
        itemDiv.appendChild(addButton);

        searchResultsContainer.appendChild(itemDiv);
    });

    searchResultsContainer.classList.remove('hidden');
    }


    // --- The click listener remains the same ---
    searchResultsContainer.addEventListener('click', (e) => {
        if (e.target.classList.contains('add-to-cart-search-btn') && !e.target.disabled) {
            const productDataString = e.target.dataset.product;
            try {
                // console.log(productDataString);
                const product = JSON.parse(productDataString);
                const existingCart = JSON.parse(localStorage.getItem('cart')) || [];
                // Check if already added *just before adding*
                const alreadyInCart = existingCart.some(item => item.product_id === product._id);
                
                if (!alreadyInCart) {
                    product.count = 1; 
                    const newCart = [...existingCart, product];
                    localStorage.setItem('cart', JSON.stringify(newCart));

                    updateCartCount();
                    e.target.textContent = 'Added'; // Update button text
                    e.target.disabled = true;     // Disable button
                    e.target.classList.add('added'); // Add class for styling
                } else {
                        // Optionally handle if somehow clicked again before disabled
                        console.log("Item already in cart");
                }

            } catch (error) {
                console.error("Failed to parse product data or add to cart:", error);
            }
        }
    });

    // --- NEW: Hide search results when clicking outside ---
    document.addEventListener('click', (e) => {
        if (!searchResultsContainer.contains(e.target) && e.target !== searchInput) {
            searchResultsContainer.classList.add('hidden');
        }
    });

    // 3. Function to render the cart items on the page
    // function renderCart() {
    //     cart = JSON.parse(localStorage.getItem('cart')) || [];
    //     document.getElementById('cart-count').textContent = cart.length;
        
    //     if (cart.length === 0) {
    //         cartItemsContainer.innerHTML = '<p>Your cart is empty.</p>';
    //         cartTotalEl.textContent = '₹0.00';
    //         placeOrderBtn.disabled = true;
    //         return;
    //     }

    //     let total = 0;
    //     cartItemsContainer.innerHTML = '';
    //     cart.forEach(item => {
    //         total += item.price;
    //         cartItemsContainer.innerHTML += `
    //             <div class="cart-item">
    //                 <img src="${item.image_url}" alt="${item.product_name}">
    //                 <p>${item.product_name}</p>
    //                 <p class="item-quantity">${item.quantity}</p>
    //                 <p>₹${item.price}</p>
    //             </div>
    //         `;
    //     });
    //     cartTotalEl.textContent = `₹${total.toFixed(2)}`;
    //     placeOrderBtn.disabled = false;
    // }

    function renderCart() {
        cart = JSON.parse(localStorage.getItem('cart')) || [];
        document.getElementById('cart-count').textContent = cart.length;

        if (cart.length === 0) {
            cartItemsContainer.innerHTML = '<p>Your cart is empty.</p>';
            cartTotalEl.textContent = '₹0.00';
            placeOrderBtn.disabled = true;
            return;
        }

        let total = 0;
        cartItemsContainer.innerHTML = ''; // Clear previous items
        cart.forEach(item => {
            // Ensure count exists, default to 1 if not
            item.count = item.count || 1;
            const itemTotalPrice = item.price * item.count;
            total += itemTotalPrice;

            // --- UPDATED HTML STRUCTURE ---
            cartItemsContainer.innerHTML += `
                <div class="cart-item" data-productid="${item._id}">
                    <img src="${item.image_url}" alt="${item.product_name}">
                    <div class="cart-item-details">
                        <p class="item-name">${item.product_name}</p>
                        <p class="item-quantity">${item.quantity}</p> 
                    </div>
                    <div class="quantity-controls">
                        <button class="quantity-btn cart-quantity-btn" data-action="decrease" data-productid="${item._id}">-</button>
                        <span class="quantity-value">${item.count}</span> 
                        <button class="quantity-btn cart-quantity-btn" data-action="increase" data-productid="${item._id}">+</button>
                    </div>
                    <p class="cart-item-price">₹${itemTotalPrice.toFixed(2)}</p>
                    <button class="delete-item-btn cart-delete-btn" data-action="delete" data-productid="${item._id}">×</button>
                </div>
            `;
        });
        cartTotalEl.textContent = `₹${total.toFixed(2)}`;
        placeOrderBtn.disabled = false;
    }


    cartItemsContainer.addEventListener('click', (e) => {
        const target = e.target;
        // Check if the clicked element is one of our cart action buttons
        if (!target.classList.contains('cart-quantity-btn') && !target.classList.contains('cart-delete-btn')) {
            return; // Ignore clicks elsewhere
        }

        const action = target.dataset.action;
        const productId = target.dataset.productid;

        if (!action || !productId) {
            console.error("Action or Product ID missing from cart button!", target.dataset);
            return;
        }

        // Find the index of the product in the cart array
        const productIndex = cart.findIndex(p => p._id === productId); // Use _id
        if (productIndex === -1) {
             console.error("Product ID not found in cart array:", productId);
             return;
        }

        let product = cart[productIndex];

        // --- Logic to update count or remove ---
        if (action === 'increase') {
            product.count = (product.count || 1) + 1;
        } else if (action === 'decrease') {
            product.count = (product.count || 1) - 1;
            if (product.count < 1) {
                // Remove item if count drops below 1
                cart.splice(productIndex, 1);
            }
        } else if (action === 'delete') {
            // Remove item directly
            cart.splice(productIndex, 1);
        }

        // --- Save the modified cart back to localStorage ---
        localStorage.setItem('cart', JSON.stringify(cart));

        // --- Re-render the cart to show changes ---
        renderCart();
    });

    // 6. Call renderCart() once when the page first loads
    renderCart();
    
    // 4. Attach the event listener to the "Place Order" button
    placeOrderBtn.addEventListener('click', async () => {
        if (cart.length === 0) return;

        placeOrderBtn.disabled = true;
        placeOrderBtn.textContent = 'Place Order';
        // placeOrderBtn.disabled = true;
        
        try {
            const orderPayload = {
                items: cart.map(item => ({
                    product_id: item._id, // Make sure you are using the correct ID field (_id from MongoDB)
                    product_name: item.product_name,
                    quantity: item.count || 1, // Use count if available, else 1
                    price_at_purchase: item.price || 0.0,
                    brand: item.brand || 'N/A',
                    sub_category: item.sub_category || 'N/A'
                })),
                total_amount: cart.reduce((sum, item) => sum + (item.price * (item.count || 1)), 0)
            };

            // Log payload for verification
            console.log("Order Payload:", JSON.stringify(orderPayload, null, 2));

            await fetchAPI('/orders/', { // Call the new endpoint
                method: 'POST',
                body: JSON.stringify(orderPayload)
            });
            const user = await fetchAPI('/users/me');
            document.getElementById('user-name-modal').textContent = user.name || 'N/A';
            document.getElementById('user-address-modal').textContent = user.address || 'N/A';
            document.getElementById('user-mobile-modal').textContent = user.mobile_number;

            orderModal.classList.remove('hidden');
            
            localStorage.removeItem('cart');
            renderCart();
        } catch(error) {
            alert(`Error placing order: ${error.message}`);
            placeOrderBtn.disabled = false;
            placeOrderBtn.textContent = 'Place Order';
        }
    });
    
    // 6. Call renderCart() once when the page first loads
    renderCart();
}); // Correctly closed event listener
const closeModalBtn = document.getElementById('close-modal-btn');
// 5. Attach the event listener to the "Close" button on the modal
closeModalBtn.addEventListener('click', () => {
    orderModal.classList.add('hidden');
});


