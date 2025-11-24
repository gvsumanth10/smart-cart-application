document.addEventListener('DOMContentLoaded', () => {
    // Check if user is logged in
    if (!localStorage.getItem('accessToken')) {
        window.location.href = 'login.html';
        return;
    }

    const smartCartForm = document.getElementById('smart-cart-form');
    const smartCartInput = document.getElementById('smart-cart-input');
    const sidePanel = document.getElementById('side-panel');
    const sidePanelContent = document.getElementById('side-panel-content');
    const sidePanelActions = document.querySelector('.side-panel-actions'); // <<<< ADD this line
    const overlay = document.getElementById('overlay');
    const cancelBtn = document.getElementById('cancel-btn');
    const addToCartBtn = document.getElementById('add-to-cart-btn');
    const toggleSmartCartBtn = document.getElementById('toggle-smart-cart');

    const searchInput = document.getElementById('product-search-input');
    const searchResultsContainer = document.getElementById('search-results-container');
    let searchDebounceTimeout;
    let currentSmartCart = [];
    // Update cart count on page load
    updateCartCount();



    const productGrid = document.getElementById('product-grid'); // Get the grid container
    const categoryFiltersContainer = document.getElementById('category-filters');

    // --- Define Categories ---
    const categories = [
        'All', // Add 'All' as the default
        'Atta, Rice, Oil & Dals',
        'Dairy, Bread & Eggs',
        'Fruits & Vegetables',
        'Masala & Dry Fruits',
        'Munchies',
        'Cold Drinks & Juices',
        'Breakfast & Sauces',
        'Meats, Fish & Eggs',
        'Frozen Food & Ice Creams',
        'Baby Food',
        'Biscuits',
        'Sweet Cravings',
        'Tea, Coffee & More'
    ];

    let currentCategory = 'All';


    // --- Populate Category Filters ---
    function populateCategories() {
        categoryFiltersContainer.innerHTML = ''; // Clear existing
        categories.forEach(category => {
            const button = document.createElement('button');
            button.className = 'category-btn';
            button.dataset.category = category; // Store category name
            button.textContent = category;
            if (category === currentCategory) {
                button.classList.add('active'); // Set initial active state
            }
            categoryFiltersContainer.appendChild(button);
        });
    }

    // --- Modified: Function to Fetch and Display Products ---
    async function loadProductGrid(category = 'All', skip = 0, limit = 20) {
        productGrid.innerHTML = '<p>Loading products...</p>'; // Show loading state
        try {
            function getRandomNumber() {
                return Math.floor(Math.random() * 250);
            }
            let endpoint = `/products/products/?skip=${getRandomNumber()}&limit=${limit}`; // Default endpoint
            if (category && category !== 'All') {
                // If a specific category is selected, use the category endpoint
                endpoint = `/products/products/category/${encodeURIComponent(category)}?skip=${getRandomNumber()}&limit=${limit}`;
            }
            const products = await fetchAPI(endpoint);
            renderProductGrid(products);
        } catch (error) {
            console.error(`Failed to load products for category "${category}":`, error);
            productGrid.innerHTML = `<p>Could not load products for ${category}.</p>`;
        }
    }


    // --- Event Listener for Category Filter Buttons ---
    categoryFiltersContainer.addEventListener('click', (e) => {
        if (e.target.classList.contains('category-btn')) {
            const selectedCategory = e.target.dataset.category;
            if (selectedCategory === currentCategory) {
                return; // Do nothing if the same category is clicked
            }
            currentCategory = selectedCategory;

            // Update active state visually
            const buttons = categoryFiltersContainer.querySelectorAll('.category-btn');
            buttons.forEach(btn => btn.classList.remove('active'));
            e.target.classList.add('active');

            // Load products for the selected category
            loadProductGrid(currentCategory);
        }
    });

    populateCategories(); // Create the category buttons
    loadProductGrid(currentCategory); // Load initial products ('All' by default)
    updateCartCount();

    // // --- NEW: Function to Fetch and Display Products in the Grid ---
    // async function loadProductGrid() {
    //     try {
    //         // Fetch a few products from your backend (adjust limit as needed)
    //         const products = await fetchAPI('/products/products/?skip=200&limit=100');
    //         renderProductGrid(products);
    //     } catch (error) {
    //         console.error("Failed to load product grid:", error);
    //         productGrid.innerHTML = '<p>Could not load products.</p>';
    //     }
    // }


    function renderProductGrid(products) {
    if (!products || products.length === 0) {
        productGrid.innerHTML = ''; // Clear if empty
        return;
    }

    const currentCart = JSON.parse(localStorage.getItem('cart')) || [];
    productGrid.innerHTML = ''; // Clear existing content

    products.forEach(p => {
        const isInCart = currentCart.some(item => item._id === p.product_id);

        // --- Create card container ---
        const card = document.createElement('div');
        card.className = 'product-card';

        // --- Image ---
        const img = document.createElement('img');
        img.src = p.image_url || 'placeholder.png';
        img.alt = p.product_name;
        card.appendChild(img);

        // --- Product name ---
        const name = document.createElement('h3');
        name.textContent = p.product_name;
        card.appendChild(name);

        // --- Quantity ---
        const quantity = document.createElement('p');
        quantity.className = 'product-quantity';
        quantity.textContent = p.quantity || '';
        card.appendChild(quantity);

        // --- Price ---
        const price = document.createElement('p');
        price.className = 'product-price';
        price.textContent = `₹${p.price.toFixed(2)}`;
        card.appendChild(price);

        // --- Add-to-cart button ---
        const button = document.createElement('button');
        button.className = 'add-to-cart-grid-btn';
        if (isInCart) {
            button.classList.add('added');
            button.disabled = true;
            button.textContent = 'Added';
        } else {
            button.textContent = '+';
        }

        // Safely store product data
        button.dataset.product = JSON.stringify(p);

        card.appendChild(button);

        // --- Append card to grid ---
        productGrid.appendChild(card);
    });
}

    // --- NEW: Event Listener for Product Grid Add Buttons ---
    productGrid.addEventListener('click', (e) => {
        if (e.target.classList.contains('add-to-cart-grid-btn') && !e.target.disabled) {
            const productDataString = e.target.dataset.product;
            try {
                const product = JSON.parse(productDataString);
                const existingCart = JSON.parse(localStorage.getItem('cart')) || [];
                const alreadyInCart = existingCart.some(item => item._id === product.product_id); // Use _id

                if (!alreadyInCart) {
                    // Important: Map product_id from schema to _id for cart consistency
                    // product._id = product.product_id;
                    // delete product.product_id; // Remove original if needed
                    product.count = 1;

                    const newCart = [...existingCart, product];
                    localStorage.setItem('cart', JSON.stringify(newCart));

                    updateCartCount();
                    e.target.textContent = 'Added'; // Update button text
                    e.target.disabled = true;
                    e.target.classList.add('added');
                }
            } catch (error) {
                console.error("Failed to parse product data or add to grid cart:", error);
            }
        }
    });

    // --- Call the function to load products when the page loads ---
    loadProductGrid();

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


    // function displaySearchResults(products) {
    //     if (!products || products.length === 0) {
    //         searchResultsContainer.innerHTML = '<p style="padding: 10px;">No products found.</p>';
    //         searchResultsContainer.classList.remove('hidden');
    //         return;
    //     }

    //     let resultsHTML = '';
    //     products.forEach(p => {
    //         // --- REMOVED THIS CHECK ---
    //         // const cart = JSON.parse(localStorage.getItem('cart')) || [];
    //         // const isInCart = cart.some(item => item.product_id === p.product_id);
    //         const encodedProduct = encodeURIComponent(JSON.stringify(p));
    //         resultsHTML += `
    //             <div class="search-result-item">
    //                 <img src="${p.image_url || 'placeholder.png'}" alt="${p.product_name}">
    //                 <div class="search-result-details">
    //                     <p class="search-result-name">${p.product_name}</p>
    //                     <p class="search-result-quantity">${p.quantity || ''}</p>
    //                 </div>
    //                 <p class="search-result-price">₹${p.price.toFixed(2)}</p>
    //                 <button class="add-to-cart-search-btn" data-product='${encodedProduct}'>
    //                     Add
    //                 </button>
    //             </div>
    //         `;
    //     });

    //     searchResultsContainer.innerHTML = resultsHTML;
    //     searchResultsContainer.classList.remove('hidden');
    // }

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


    // Handle Smart Cart form submission
    smartCartForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const dishQuery = smartCartInput.value;
        if (!dishQuery) return;
        
        const selectedMode = document.querySelector('input[name="optimization_mode"]:checked').value;
        console.log("Selected Optimization Mode:", selectedMode); // For debugging
        
        // Show loading state
        sidePanelContent.innerHTML = '<p>Creating your cart...</p>';
        const totalEl = document.getElementById('side-panel-total');
        if (totalEl) {
            totalEl.innerHTML = ''; // <<<<<<< CLEAR the total price display
        }
        openSidePanel();

        try {
            const data = await fetchAPI('/smart-cart/generate-cart', {
                method: 'POST',
                body: JSON.stringify({ dish_query: dishQuery, optimization_mode: selectedMode}),
            });
            currentSmartCart = data.final_cart;
            renderSidePanel(currentSmartCart);
            toggleSmartCartBtn.classList.remove('hidden');
        } catch (error) {
            sidePanelContent.innerHTML = `<p>Error: ${error.message}</p>`;
        }
    });

    toggleSmartCartBtn.addEventListener('click', () => {
        if (currentSmartCart && currentSmartCart.length > 0) {
            renderSidePanel(currentSmartCart);
            openSidePanel();
        }
        else {
            alert("No previous Smart Cart found.");
        }
    });

    function renderSidePanel(products) {
        if (!products || products.length === 0) {
            sidePanelContent.innerHTML = '<h3>Smart Cart</h3><p>No products found for this dish.</p>';
            sidePanelActions.style.display = 'none'; // Hide buttons if empty
            return;
        }
        
        // --- UPDATED HTML STRUCTURE ---
        let productsHTML = '<h3>Your Smart Cart</h3>';
        let totalPrice = 0;
        products.forEach((p,index) => {
            console.log(`Product ${index} data received:`, p);
            const itemCount = p.count || 1;
            const itemTotalPrice = p.price * itemCount;
            totalPrice += itemTotalPrice;
            
            productsHTML += `
                <div class="side-panel-item" data-productid="${p._id}">
                    <img src="${p.image_url}" alt="${p.product_name}">
                    <div class="item-details">
                        <p class="item-name">${p.product_name}</p>
                        ${p.recommended ? '<span class="recommendation-tag">⭐ Recommended for you</span>' : ''}
                        <p class="item-quantity">${p.quantity}</p>
                        <div class="quantity-controls">
                            <button class="quantity-btn" data-action="decrease" data-productid="${p._id}">-</button>
                            <span class="quantity-value">${itemCount}</span> 
                            <button class="quantity-btn" data-action="increase" data-productid="${p._id}">+</button>
                        </div>
                    </div>
                    <p class="item-price">₹${itemTotalPrice.toFixed(2)}</p> 
                    <button class="delete-item-btn" data-action="delete" data-productid="${p._id}">×</button>
                </div>
            `;
        });
        sidePanelContent.innerHTML = productsHTML;

        
        
        // Add total price display if it doesn't exist
        if (!document.getElementById('side-panel-total')) {
            sidePanelActions.insertAdjacentHTML('beforebegin', '<div class="side-panel-total" id="side-panel-total"></div>');
        }
        document.getElementById('side-panel-total').innerHTML = `<strong>Total: ₹${totalPrice.toFixed(2)}</strong>`;
        sidePanelActions.style.display = 'block'; // Show buttons
    }
    
    sidePanelContent.addEventListener('click', (e) => {
        const target = e.target;
        // Check if the clicked element IS one of our buttons
        if (!target.classList.contains('quantity-btn') && !target.classList.contains('delete-item-btn')) {
            console.log("Clicked non-button element inside panel.");
            return; // Ignore clicks on images, text, etc.
        }

        const action = target.dataset.action;
        const productId = target.dataset.productid;
        console.log(">>> Button Click Detected:", { action, productId }); // <-- Log 1

        if (!action || !productId) {
            console.error("Action or Product ID missing from button!", target);
            return;
        }

        // Find the index of the product in our current cart array
        const productIndex = currentSmartCart.findIndex(p => p._id === productId);
        console.log("Found product index:", productIndex); // <-- Log 2
        if (productIndex === -1) {
             console.error("Product ID not found in currentSmartCart array:", productId);
             return; // Should not happen if rendering is correct
        }

        let product = currentSmartCart[productIndex];
        // Log a DEEP COPY before changing, otherwise log might show the final state
        console.log("Product state BEFORE change:", JSON.parse(JSON.stringify(product))); // <-- Log 3

        // --- Logic to update count or remove ---
        if (action === 'increase') {
            product.count = (product.count || 1) + 1;
        } else if (action === 'decrease') {
            product.count = (product.count || 1) - 1;
            if (product.count < 1) {
                // Remove item if count drops below 1
                console.log("Count reached 0, removing item:", productId);
                currentSmartCart.splice(productIndex, 1);
            }
        } else if (action === 'delete') {
            // Remove item directly
            console.log("Deleting item:", productId);
            currentSmartCart.splice(productIndex, 1);
        }

        // Log the state AFTER changing
        if (productIndex < currentSmartCart.length && currentSmartCart[productIndex]._id === productId) {
             // Only log if the product wasn't deleted
            console.log("Product state AFTER change:", JSON.parse(JSON.stringify(product))); // <-- Log 4
        }
        console.log("Full cart state AFTER change:", JSON.parse(JSON.stringify(currentSmartCart))); // <-- Log 5


        // Re-render the side panel with updated counts/items and total price
        console.log("<<< Re-rendering side panel..."); // <-- Log 6
        renderSidePanel(currentSmartCart);
    });

    
    // --- Panel Controls ---
    function openSidePanel() {
        sidePanel.classList.add('is-open');
        overlay.classList.add('is-visible');
    }

    function closeSidePanel() {
        sidePanel.classList.remove('is-open');
        overlay.classList.remove('is-visible');
    }
    
    cancelBtn.addEventListener('click', closeSidePanel);
    overlay.addEventListener('click', closeSidePanel);
    
    addToCartBtn.addEventListener('click', () => {
        // Get the existing cart from storage, or start with an empty array
        const existingCart = JSON.parse(localStorage.getItem('cart')) || [];
        
        // Add the new items from the side panel to the main cart
        const newCart = existingCart.concat(currentSmartCart);

        // Save the updated cart back to localStorage
        localStorage.setItem('cart', JSON.stringify(newCart));

        alert(`${currentSmartCart.length} items added to your cart!`);
        updateCartCount();
        closeSidePanel();
    });

    function updateCartCount() {
        const cart = JSON.parse(localStorage.getItem('cart')) || [];
        document.getElementById('cart-count').textContent = cart.length;
    }
});