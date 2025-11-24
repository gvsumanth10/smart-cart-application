from fastapi import APIRouter, HTTPException, status, Depends
from app.services import nlp_service, product_mapping_service, recommendation_service
from app.schemas.smart_cart import DishRequest, Ingredient, MappingTestResponse, SmartCartResponse
from typing import List, Dict
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.product import Product as ProductSchema
from app.db.session import get_db, mongo_db
from sqlalchemy.orm import Session
from bson import ObjectId
from pymongo.errors import PyMongoError
from app.services.recommendation_service import get_user_preferences_by_keyword, KEYWORD_PATTERN
from collections import Counter

router = APIRouter()

@router.post("/generate-ingredients", response_model=list)
def generate_ingredients(request: DishRequest):
    """
    Generate a list of ingredients for a given dish using the Gemini API.
    """
    try:
        ingredients = nlp_service.get_ingredients_from_dish(request.dish_query, request.user_location)

        if ingredients is None:
            raise HTTPException(
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail = "Could not process the dish name. Please try again."
            )
        
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(re))
    
    return ingredients

@router.post("/test-mapping", response_model=MappingTestResponse)
def test_product_mapping(request: DishRequest):
    """
    TEST ENDPOINT: Takes a dish query, gets ingredients from the LLM,
    and returns the direct output of the product mapping service.
    """
    # Step 1: Get ingredients from the dish query

    try:
        generic_ingredients = nlp_service.get_ingredients_from_dish(request.dish_query, request.user_location)
        if not generic_ingredients:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No ingredients found for the provided dish query."
            )
        # Step 2: Pass the ingredients to the mapping service

        mapped_products, not_found_ingredients = product_mapping_service.map_ingredients_to_products(generic_ingredients)

        # Step 3: Return the response

        # return MappingTestResponse(
        #     matched_products=mapped_products,
        #     not_found_ingredients=not_found_ingredients
        # )
    
        return {"matched_products": mapped_products, "not_found_ingredients": not_found_ingredients}
    
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(re))
    


# @router.post("/generate-cart", response_model=SmartCartResponse)
# def generate_full_smart_cart(
#     request: DishRequest,
#     db: Session = Depends(get_db), # Keep DB session for user auth
#     current_user: User = Depends(get_current_user)
# ):
#     """
#     Orchestrates the full smart cart process: NLP -> Mapping -> Recommendation -> Optimization.
#     Includes product swapping based on user preferences.
#     """
#     # Step 1: Get ingredients from AI
#     # generic_ingredients = nlp_service.get_ingredients_from_dish(request.dish_query, request.user_location)
#     # if not generic_ingredients:
#     #     raise HTTPException(status_code=500, detail="Could not generate ingredients from the dish name.")

#     # # Step 2: Get initial best-matched products
#     # # CORRECTED: Pass optimization_mode to the mapping service
#     # matched_products, not_found = product_mapping_service.map_ingredients_to_products(generic_ingredients, request.optimization_mode)

#     # # Step 3: Get detailed user preferences
#     # user_preferences = recommendation_service.get_user_preferences(user_id=current_user.user_id)

#     # # --- Step 4: Build Final Cart with Swapping Logic ---
#     # final_cart_products = []
#     # total_price = 0.0
#     # products_collection = mongo_db.get_collection("raw_products")
#     # added_product_ids = set()  # To avoid duplicates

#     # for initial_product in matched_products:
#     #     # Start with the product identified by the mapping service
#     #     # Ensure it's a dictionary (it should be coming from Mongo)
#     #     if not isinstance(initial_product, dict):
#     #          print(f"Warning: Skipping non-dict item from mapping: {initial_product}")
#     #          continue
#     #     selected_product_dict = initial_product.copy() # Work with a copy
#     #     is_recommended = False

#     #     if request.optimization_mode == "Brand Preference":
#     #         product_category = selected_product_dict.get('sub_category')
            
#     #         if product_category and product_category in user_preferences:
#     #             preferences = user_preferences[product_category]
#     #             preferred_product_id_str = preferences.get('preferred_product_id')
#     #             preferred_brand = preferences.get('preferred_brand')

#     #             # Preference Check 1: Specific Product ID
#     #             if preferred_product_id_str:
#     #                 try:
#     #                     preferred_product_doc = products_collection.find_one({
#     #                         "_id": ObjectId(preferred_product_id_str),
#     #                         "stock_status": "In Stock"
#     #                     })
#     #                     if preferred_product_doc:
#     #                         # Convert MongoDB doc to dict suitable for processing
#     #                         temp_dict = dict(preferred_product_doc)
#     #                         # Ensure _id is stringified BEFORE assigning
#     #                         temp_dict['_id'] = str(temp_dict['_id']) 
                            
#     #                         selected_product_dict = temp_dict # SWAP
#     #                         is_recommended = True
#     #                         print(f"  -> Recommendation Swap (Product ID): Found preferred '{selected_product_dict.get('product_name')}'")
#     #                 # except PyMongoError as e: # Catch only expected DB errors
#     #                 #      print(f"DB Error looking up preferred product {preferred_product_id_str}: {e}")
#     #                 except Exception as e: # Catch ObjectId errors or others
#     #                      print(f"Error processing/finding preferred product ID {preferred_product_id_str}: {e}")

#     #             # Preference Check 2: Brand (Only if specific product wasn't swapped)
#     #             if not is_recommended and preferred_brand and selected_product_dict.get('brand') != preferred_brand:
#     #                 try:
#     #                     # Look for the preferred brand within the same subcategory
#     #                     brand_match_doc = products_collection.find_one({
#     #                         "sub_category": product_category,
#     #                         "brand": preferred_brand,
#     #                         "stock_status": "In Stock"
#     #                     }, sort=[("rating", -1)]) # Prioritize higher rating if multiple exist

#     #                     if brand_match_doc:
#     #                         temp_dict = dict(brand_match_doc)
#     #                         temp_dict['_id'] = str(temp_dict['_id']) # Stringify ID
                            
#     #                         selected_product_dict = temp_dict # SWAP
#     #                         is_recommended = True
#     #                         print(f"  -> Recommendation Swap (Brand): Found preferred brand '{preferred_brand}' product '{selected_product_dict.get('product_name')}'")
#     #                 # except PyMongoError as e:
#     #                 #      print(f"DB Error looking up preferred brand {preferred_brand}: {e}")
#     #                 except Exception as e:
#     #                         print(f"Error processing/finding preferred brand {preferred_brand}: {e}")

#     #     # Add the 'recommended' flag to the final selected product dictionary
#     #     selected_product_dict['recommended'] = is_recommended


#     #     product_id_to_add = selected_product_dict.get('_id')
#     #     if not product_id_to_add:
#     #         print(f"Warning: Selected product missing '_id', skipping: {selected_product_dict.get('product_name')}")
#     #         continue

#     #     if product_id_to_add in added_product_ids:
#     #         print(f"Info: Skipping duplicate product '{selected_product_dict.get('product_name')}' with ID {product_id_to_add}")
#     #         continue
        
#     #     # Validate the final dictionary and append the Pydantic model to the list
#     #     try:
#     #         if isinstance(selected_product_dict.get('_id'), ObjectId):
#     #              selected_product_dict['_id'] = str(selected_product_dict['_id'])

#     #         validated_product = ProductSchema.model_validate(selected_product_dict)
#     #         final_cart_products.append(validated_product)
#     #         total_price += validated_product.price or 0.0
#     #         added_product_ids.add(product_id_to_add) # <<<< NEW: Record the added ID

#     #     except Exception as e:
#     #          print(f"Error validating final product '{selected_product_dict.get('product_name')}': {e}")

#     generic_ingredients = nlp_service.get_ingredients_from_dish(request.dish_query, request.user_location)
#     if not generic_ingredients: raise HTTPException(status_code=500, detail="Could not generate ingredients.")

#     # Step 2: Get initial matched products
#     matched_products, not_found = product_mapping_service.map_ingredients_to_products(generic_ingredients, request.optimization_mode)

#     # --- Step 3: Get Keyword-Based User Preferences ---
#     keyword_preferences = get_user_preferences_by_keyword(user_id=current_user.user_id)

#     # --- Step 4: Build Final Cart ---
#     final_cart_products = []
#     total_price = 0.0
#     products_collection = mongo_db.get_collection("raw_products")
#     added_product_ids = set()
#     ingredient_index = -1 # Keep track of which ingredient we're processing

#     for initial_product in matched_products:
#         ingredient_index += 1 # Increment index for each mapped product
#         if not isinstance(initial_product, dict): continue
#         selected_product_dict = initial_product.copy()
#         is_recommended = False
        
#         # Get the original ingredient name from the AI's list for this product
#         original_ingredient_name = generic_ingredients[ingredient_index].get("ingredient_name", "").lower()

#         if request.optimization_mode == "Brand Preference":
            
#             # --- MODIFIED: Use ingredient name to find preference ---
#             preferred_brand = None
#             # Find a keyword from the ingredient name (e.g., "Cow Ghee" -> "ghee")
#             ingredient_match = KEYWORD_PATTERN.search(original_ingredient_name)
#             if ingredient_match:
#                 ingredient_keyword = ingredient_match.group(1).lower()
#                 preferred_brand = keyword_preferences.get(ingredient_keyword)
#                 print(f"  -> Found keyword '{ingredient_keyword}' in '{original_ingredient_name}', preferred brand: {preferred_brand}")

#             # --- Swapping Logic (Now uses preferred_brand found above) ---
#             if preferred_brand and selected_product_dict.get('brand') != preferred_brand:
#                 try:
#                     # Look for a product matching the preferred brand AND the original ingredient context
#                     # Search within the same subcategory for better relevance initially
#                     product_category = selected_product_dict.get('sub_category')
#                     brand_match_doc = None
#                     if product_category:
#                         brand_match_doc = products_collection.find_one({
#                             "sub_category": product_category,
#                             "brand": preferred_brand,
#                             # Add text search for ingredient name? - More complex, maybe later
#                             # "$text": {"$search": original_ingredient_name},
#                             "stock_status": "In Stock"
#                         }, sort=[("rating", -1)]) # Prioritize higher rating

#                     # Fallback: Search without category if not found
#                     if not brand_match_doc:
#                          brand_match_doc = products_collection.find_one({
#                             "brand": preferred_brand,
#                             "$text": {"$search": original_ingredient_name}, # Use text search as fallback
#                             "stock_status": "In Stock"
#                         }, sort=[('score', {'$meta': 'textScore'}), ("rating", -1)])


#                     if brand_match_doc:
#                         temp_dict = dict(brand_match_doc); temp_dict['_id'] = str(temp_dict['_id'])
#                         selected_product_dict = temp_dict # SWAP
#                         is_recommended = True
#                         print(f"  -> Recommendation Swap (Brand by Keyword): Swapped to '{selected_product_dict.get('product_name')}'")
#                 except Exception as e:
#                      print(f"Error processing preferred brand {preferred_brand} for {original_ingredient_name}: {e}")
#             # --- End Swapping Logic ---

#         selected_product_dict['recommended'] = is_recommended

#         # --- Duplicate Check & Validation (remains the same) ---
#         product_id_to_add = selected_product_dict.get('_id')
#         if not product_id_to_add: continue
#         if product_id_to_add in added_product_ids:
#             print(f"  -> Skipping duplicate product: '{selected_product_dict.get('product_name')}'")
#             continue
#         try:
#              if isinstance(selected_product_dict.get('_id'), ObjectId): selected_product_dict['_id'] = str(selected_product_dict['_id'])
#              validated_product = ProductSchema.model_validate(selected_product_dict)
#              final_cart_products.append(validated_product)
#              total_price += validated_product.price or 0.0
#              added_product_ids.add(product_id_to_add)
#         except Exception as e: print(f"Error validating final product '{selected_product_dict.get('product_name')}': {e}")

#     return SmartCartResponse(
#         final_cart=final_cart_products,
#         not_found_ingredients=not_found,
#         total_price=round(total_price, 2)
#     )
            
@router.post("/generate-cart", response_model=SmartCartResponse)
def generate_full_smart_cart(
    request: DishRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Orchestrates the full smart cart process: NLP -> Mapping -> Recommendation -> Optimization.
    This is the final, protected endpoint.
    """
    # Step 1: Get ingredients
    generic_ingredients = nlp_service.get_ingredients_from_dish(request.dish_query, request.user_location)
    if not generic_ingredients:
        raise HTTPException(status_code=500, detail="Could not generate ingredients from the dish name.")

    # Step 2: Get initial matched products
    matched_products, not_found = product_mapping_service.map_ingredients_to_products(generic_ingredients, request.optimization_mode)
    
    # Step 3: Get user preferences
    # Using the keyword-based service
    keyword_preferences = recommendation_service.get_user_preferences_by_keyword(user_id=current_user.user_id)
    global_preferences = recommendation_service.get_global_preferences_by_keyword() # Cached call
    
    # Step 4: Build the final cart
    final_cart_products = []
    total_price = 0.0
    products_collection = mongo_db.get_collection("raw_products")
    added_product_ids = set()
    ingredient_index = -1 # To track which ingredient we're on

    for initial_product in matched_products:
        ingredient_index += 1
        if not isinstance(initial_product, dict): continue
        
        selected_product_dict = initial_product.copy()
        is_recommended = False
        preferred_product_id_str = None # Store preference here
        
        # Get the original ingredient name from the AI's list
        original_ingredient_name = generic_ingredients[ingredient_index].get("ingredient_name", "").lower()

        # --- CORRECTED CHECK: Use "Brand Preference" (with space) ---
        if request.optimization_mode == "Brand Preference":
            
            # Find the core keyword (e.g., "ghee") from the ingredient name (e.g., "clarified butter")
            ingredient_match = recommendation_service.KEYWORD_PATTERN.search(original_ingredient_name)
            
            if ingredient_match:
                ingredient_keyword = ingredient_match.group(1).lower()
                preferences = keyword_preferences.get(ingredient_keyword)
                is_global_fallback = False
                
                if not preferences:
                    preferences = global_preferences.get(ingredient_keyword)
                    if preferences:
                        is_global_fallback = True

                if preferences:
                    preferred_product_id_str = preferences.get('preferred_product_id')
                    preferred_brand = preferences.get('preferred_brand')

                    if is_global_fallback:
                        print(f"  -> No user pref for '{ingredient_keyword}'. Using GLOBAL fallback: Brand {preferred_brand}, Product {preferred_product_id_str}")
                    else:
                        print(f"  -> Found USER pref for '{ingredient_keyword}': Brand {preferred_brand}, Product {preferred_product_id_str}")

                        
                    print(f"  -> Found keyword '{ingredient_keyword}' in '{original_ingredient_name}', Prefers ID: {preferred_product_id_str}, Brand: {preferred_brand}")

                    # --- SWAP LOGIC ---
                    # Preference 1: Specific Product ID
                    if preferred_product_id_str and selected_product_dict.get('_id') != preferred_product_id_str:
                        try:
                            preferred_product_doc = products_collection.find_one({
                                "_id": ObjectId(preferred_product_id_str), "stock_status": "In Stock"
                            })
                            if preferred_product_doc:
                                temp_dict = dict(preferred_product_doc); temp_dict['_id'] = str(temp_dict['_id'])
                                selected_product_dict = temp_dict # SWAP
                                is_recommended = True
                                print(f"  -> Recommendation Swap (Product ID): Found preferred '{selected_product_dict.get('product_name')}'")
                        except Exception as e:
                             print(f"Error processing preferred product ID {preferred_product_id_str}: {e}")

                    # Preference 2: Brand (Only if specific product wasn't swapped)
                    if not is_recommended and preferred_brand and selected_product_dict.get('brand') != preferred_brand:
                        try:
                            brand_match_doc = products_collection.find_one({
                                "$text": {"$search": original_ingredient_name}, # Ensure it matches ingredient
                                "brand": preferred_brand,
                                "stock_status": "In Stock"
                            }, sort=[('score', {'$meta': 'textScore'}), ("rating", -1)])
                            
                            if brand_match_doc:
                                temp_dict = dict(brand_match_doc); temp_dict['_id'] = str(temp_dict['_id'])
                                selected_product_dict = temp_dict # SWAP
                                is_recommended = True
                                print(f"  -> Recommendation Swap (Brand): Found preferred brand '{preferred_brand}'")
                        except Exception as e:
                             print(f"Error processing preferred brand {preferred_brand}: {e}")

        # --- NEW LOGIC: Tag as "Recommended" if it MATCHES, even if no swap occurred ---
        # Ensure _id is a string for comparison
        final_product_id_str = str(selected_product_dict.get('_id')) 
        
        if not is_recommended and preferred_product_id_str and final_product_id_str == preferred_product_id_str:
            is_recommended = True
            print(f"  -> Recommendation Match: '{selected_product_dict.get('product_name')}' was already the preferred item.")
        
        selected_product_dict['recommended'] = is_recommended

        # --- Duplicate Check ---
        product_id_to_add = str(selected_product_dict.get('_id'))
        if not product_id_to_add: continue
        if product_id_to_add in added_product_ids:
            print(f"  -> Skipping duplicate product: '{selected_product_dict.get('product_name')}'")
            continue
            
        # --- Validation and Appending ---
        try:
             validated_product = ProductSchema.model_validate(selected_product_dict)
             final_cart_products.append(validated_product)
             total_price += validated_product.price or 0.0
             added_product_ids.add(product_id_to_add)
        except Exception as e:
             print(f"Error validating final product '{selected_product_dict.get('product_name')}': {e}. Data: {selected_product_dict}")

    # --- RETURN STATEMENT ---
    # Ensure the old, broken loop is GONE from the end of this function
    return SmartCartResponse(
        final_cart=final_cart_products,
        not_found_ingredients=not_found,
        total_price=round(total_price, 2)
    )

