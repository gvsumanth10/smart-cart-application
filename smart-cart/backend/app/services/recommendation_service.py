# from typing import Dict, List
# from collections import Counter
# from app.db.session import mongo_db # Import the MongoDB client directly
# from pymongo.errors import PyMongoError
# import re

# CORE_INGREDIENT_KEYWORDS = [
#     "chicken", "beef", "pork", "fish", "tofu", "lentils", "beans",
#     "rice", "pasta", "potato", "tomato", "onion", "garlic", "carrot",
#     "pepper", "cheese", "milk", "egg", "flour", "sugar", "butter", "ghee", "cheese", "yogurt", "curd", "paneer", "atta", "wheat", "maida", "moong", "rajma", "dal", "oil", "flour", "dalia", "suji"
# ]

# KEYWORD_PATTERN = re.compile(r'\b(' + '|'.join(CORE_INGREDIENT_KEYWORDS) + r')\b', re.IGNORECASE)

# # def get_user_preferences(user_id: int) -> Dict[str, Dict[str, str]]:
# #     """
# #     Analyzes a user's purchase history from the MongoDB 'orders' collection
# #     to determine their preferred brand and most frequent product
# #     for each product sub-category.

# #     Returns a dictionary mapping:
# #     sub_category -> {'preferred_brand': brand_name, 'preferred_product_id': product_id_str}
# #     """
# #     print(f"--- Building recommendation profile for User ID: {user_id} from MongoDB ---")
# #     orders_collection = mongo_db.get_collection("orders")
    
# #     # --- Step 1: Fetch relevant purchase history from MongoDB ---
# #     try:
# #         # Find all orders placed by this user
# #         user_orders = list(orders_collection.find({"user_id": user_id}))
# #     except PyMongoError as e:
# #         print(f"Database error fetching orders for user {user_id}: {e}")
# #         return {} # Return empty preferences on DB error

# #     if not user_orders:
# #         print("  -> No purchase history found in MongoDB for this user.")
# #         return {}

# #     # --- Step 2: Aggregate purchase counts ---
# #     brand_counts_per_category = {}
# #     product_counts_per_category = {}

# #     for order in user_orders:
# #         for item in order.get("items", []):
# #             sub_category = item.get("sub_category")
# #             brand = item.get("brand")
# #             product_id = item.get("product_id") # Assuming this is the MongoDB _id as a string
# #             quantity = item.get("quantity", 1) # Use quantity purchased

# #             if not sub_category: # Skip items without a sub_category
# #                 continue

# #             # Count brand frequency
# #             if brand:
# #                 if sub_category not in brand_counts_per_category:
# #                     brand_counts_per_category[sub_category] = Counter()
# #                 brand_counts_per_category[sub_category][brand] += quantity

# #             # Count specific product frequency
# #             if product_id:
# #                 if sub_category not in product_counts_per_category:
# #                     product_counts_per_category[sub_category] = Counter()
# #                 product_counts_per_category[sub_category][product_id] += quantity

# #     # --- Step 3: Determine preferred brand and product for each category ---
# #     user_preferences = {}
    
# #     # Combine all unique sub-categories encountered
# #     all_sub_categories = set(brand_counts_per_category.keys()) | set(product_counts_per_category.keys())

# #     for category in all_sub_categories:
# #         user_preferences[category] = {
# #             'preferred_brand': None,
# #             'preferred_product_id': None
# #         }
        
# #         # Find preferred brand
# #         if category in brand_counts_per_category and brand_counts_per_category[category]:
# #             preferred_brand = brand_counts_per_category[category].most_common(1)[0][0]
# #             user_preferences[category]['preferred_brand'] = preferred_brand
            
# #         # Find preferred product ID
# #         if category in product_counts_per_category and product_counts_per_category[category]:
# #             preferred_product_id = product_counts_per_category[category].most_common(1)[0][0]
# #             user_preferences[category]['preferred_product_id'] = preferred_product_id
            
# #     print(f"  -> Generated Preferences: {user_preferences}")
# #     return user_preferences


# def get_user_preferences_by_keyword(user_id: int) -> Dict[str, str]:
#     """
#     Analyzes purchase history from MongoDB 'orders' based on product name keywords
#     to determine the preferred brand for each core ingredient type.

#     Returns a dictionary mapping:
#     ingredient_keyword -> preferred_brand_name
#     """
#     print(f"--- Building keyword recommendation profile for User ID: {user_id} ---")
#     orders_collection = mongo_db.get_collection("orders")
    
#     try:
#         user_orders = list(orders_collection.find({"user_id": user_id}))
#     except PyMongoError as e:
#         print(f"Database error fetching orders for user {user_id}: {e}")
#         return {}

#     if not user_orders:
#         print("  -> No purchase history found in MongoDB for this user.")
#         return {}

#     # --- Aggregate brand counts per identified keyword ---
#     brand_counts_per_keyword = {}

#     for order in user_orders:
#         for item in order.get("items", []):
#             product_name = item.get("product_name")
#             brand = item.get("brand")
#             quantity = item.get("quantity", 1)

#             if not product_name or not brand:
#                 continue

#             # Find the first matching core keyword in the product name
#             match = KEYWORD_PATTERN.search(product_name)
#             if match:
#                 keyword = match.group(1).lower() # Get the matched keyword in lowercase

#                 if keyword not in brand_counts_per_keyword:
#                     brand_counts_per_keyword[keyword] = Counter()
#                 brand_counts_per_keyword[keyword][brand] += quantity

#     # --- Determine preferred brand for each keyword ---
#     keyword_preferences = {}
#     for keyword, counts in brand_counts_per_keyword.items():
#         if counts:
#             preferred_brand = counts.most_common(1)[0][0]
#             keyword_preferences[keyword] = preferred_brand
            
#     print(f"  -> Generated Keyword Preferences: {keyword_preferences}")
#     return keyword_preferences

from typing import Dict, List
from collections import Counter
from app.db.session import mongo_db
from pymongo.errors import PyMongoError
import re
from functools import lru_cache

CORE_INGREDIENT_KEYWORDS = [
    "chicken", "beef", "pork", "fish", "tofu", "lentils", "beans",
    "rice", "pasta", "potato", "tomato", "onion", "garlic", "carrot",
    "pepper", "cheese", "milk", "egg", "flour", "sugar", "butter", "ghee", "cheese", "yogurt", "curd", "paneer", "atta", "wheat", "maida", "moong", "rajma", "dal", "oil", "flour", "dalia", "suji"
]

KEYWORD_PATTERN = re.compile(r'\b(' + '|'.join(CORE_INGREDIENT_KEYWORDS) + r')\b', re.IGNORECASE)

def get_user_preferences_by_keyword(user_id: int) -> Dict[str, Dict[str, str]]: # <<< Return type updated
    """
    Analyzes purchase history from MongoDB 'orders' based on product name keywords
    to determine the preferred brand AND most frequent product for each core ingredient.

    Returns a dictionary mapping:
    ingredient_keyword -> {'preferred_brand': brand_name, 'preferred_product_id': product_id_str}
    """
    print(f"--- Building keyword/product recommendation profile for User ID: {user_id} ---")
    orders_collection = mongo_db.get_collection("orders")
    
    try:
        user_orders = list(orders_collection.find({"user_id": user_id}))
    except PyMongoError as e:
        print(f"Database error fetching orders for user {user_id}: {e}")
        return {}

    if not user_orders:
        print("  -> No purchase history found in MongoDB for this user.")
        return {}

    # --- Aggregate counts for both brand and product_id ---
    brand_counts_per_keyword = {}
    product_counts_per_keyword = {} # <<< NEW: To count specific products

    for order in user_orders:
        for item in order.get("items", []):
            product_name = item.get("product_name")
            brand = item.get("brand")
            product_id = item.get("product_id") # <<< Get the product's _id
            quantity = item.get("quantity", 1)

            if not product_name or not brand or not product_id:
                continue

            match = KEYWORD_PATTERN.search(product_name)
            if match:
                keyword = match.group(1).lower()

                # Count brand frequency
                if keyword not in brand_counts_per_keyword:
                    brand_counts_per_keyword[keyword] = Counter()
                brand_counts_per_keyword[keyword][brand] += quantity

                # <<< NEW: Count product frequency ---
                if keyword not in product_counts_per_keyword:
                    product_counts_per_keyword[keyword] = Counter()
                product_counts_per_keyword[keyword][product_id] += quantity
                # --- END NEW ---

    # --- Determine preferred brand AND product for each keyword ---
    keyword_preferences = {}
    all_keywords = set(brand_counts_per_keyword.keys()) | set(product_counts_per_keyword.keys())

    for keyword in all_keywords:
        # Initialize the preference object for this keyword
        keyword_preferences[keyword] = {
            'preferred_brand': None,
            'preferred_product_id': None
        }

        # Find preferred brand
        if keyword in brand_counts_per_keyword and brand_counts_per_keyword[keyword]:
            preferred_brand = brand_counts_per_keyword[keyword].most_common(1)[0][0]
            keyword_preferences[keyword]['preferred_brand'] = preferred_brand
            
        # <<< NEW: Find preferred product ID ---
        if keyword in product_counts_per_keyword and product_counts_per_keyword[keyword]:
            preferred_product_id = product_counts_per_keyword[keyword].most_common(1)[0][0]
            keyword_preferences[keyword]['preferred_product_id'] = preferred_product_id
        # --- END NEW ---
            
    print(f"  -> Generated Keyword Preferences (with Product ID): {keyword_preferences}")
    return keyword_preferences

# --- NEW: Function for Global ("Cold Start") Preferences ---
@lru_cache(maxsize=1) # Cache the result. maxsize=1 means it only stores the one, global result.
def get_global_preferences_by_keyword() -> Dict[str, Dict[str, str]]:
    """
    Analyzes ALL purchase history from MongoDB 'orders' to determine the
    globally most popular brand and product for each core ingredient.
    This is used as a fallback for new users.
    """
    print(f"--- Building GLOBAL recommendation profile (Cold Start Fallback) ---")
    orders_collection = mongo_db.get_collection("orders")
    
    try:
        # Query for ALL orders (no user_id filter)
        all_orders = list(orders_collection.find({}))
    except PyMongoError as e:
        print(f"Database error fetching ALL orders for global preferences: {e}")
        return {}

    if not all_orders:
        print("  -> No orders found in database to build global preferences.")
        return {}

    # --- (Aggregation logic is the same, but runs on ALL orders) ---
    brand_counts_per_keyword = {}
    product_counts_per_keyword = {}
    
    for order in all_orders:
        for item in order.get("items", []):
            product_name = item.get("product_name")
            brand = item.get("brand")
            product_id = item.get("product_id")
            quantity = item.get("quantity", 1)
            if not product_name or not brand or not product_id: continue
            match = KEYWORD_PATTERN.search(product_name)
            if match:
                keyword = match.group(1).lower()
                if keyword not in brand_counts_per_keyword: brand_counts_per_keyword[keyword] = Counter()
                brand_counts_per_keyword[keyword][brand] += quantity
                if keyword not in product_counts_per_keyword: product_counts_per_keyword[keyword] = Counter()
                product_counts_per_keyword[keyword][product_id] += quantity
    
    # --- (Preference calculation is the same) ---
    global_preferences = {}
    all_keywords = set(brand_counts_per_keyword.keys()) | set(product_counts_per_keyword.keys())
    for keyword in all_keywords:
        global_preferences[keyword] = {'preferred_brand': None, 'preferred_product_id': None}
        if keyword in brand_counts_per_keyword:
            global_preferences[keyword]['preferred_brand'] = brand_counts_per_keyword[keyword].most_common(1)[0][0]
        if keyword in product_counts_per_keyword:
            global_preferences[keyword]['preferred_product_id'] = product_counts_per_keyword[keyword].most_common(1)[0][0]
            
    print(f"  -> Generated GLOBAL Preferences: {global_preferences}")
    return global_preferences