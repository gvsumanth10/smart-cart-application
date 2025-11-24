from app.db.session import mongo_db
from app.utils.quantity_parser import normalize_quantity_to_grams
from typing import List, Dict, Tuple
from thefuzz import process, fuzz

def map_ingredients_to_products(ingredients: List[Dict], optimization_mode) -> Tuple[List[Dict], List[str]]:
    """
    Maps a list of ingredients to the best-matching products from the MongoDB Catalogue, Prioritizing the nearest appropriate quantity."""

    products_collection = mongo_db.get_collection("raw_products")

    final_product_list = []
    not_found_ingredients = []

    for item in ingredients:
        ingredient_name = item.get("ingredient_name")
        if not ingredient_name:
            continue
        required_quantity = item.get("quantity")
        main_cat_hints = item.get("main_category_hints",[])
        sub_cat_hints = item.get("sub_category_hints",[])
        # synonyms = ' '.join(item.get('synonyms', []))
        search_term_hints = item.get("search_term", [ingredient_name])
        negative_keywords = item.get("negative_keywords",[])


        # search_query = f'"{ingredient_name}" {synonyms}'

        print(f'---- Mapping ingredient: {ingredient_name} with required quantity: {required_quantity} ----')

        matching_products = []

        # Multi-Step Prioritized Search
        for search_term in search_term_hints:
            # Add negative keywords to the search term

            full_search_query = search_term

            if negative_keywords:
                full_search_query += " " + " ".join([f'-{word}' for word in negative_keywords])

            threshold = 0
            # 1. Strict Search (sub-category)
            if sub_cat_hints:
                query = {"$text": {"$search":full_search_query}, "sub_category": {"$in": sub_cat_hints}, "stock_status": "In Stock"}
                # if ingredient_name == "Basmati Rice":
                #     print(query)
                results = list(products_collection.find(query, {'score': {'$meta': 'textScore'}}).sort([('score', {'$meta': 'textScore'}), ('rating', -1)]))
                
                if results:
                    top_score = results[0]['score']
                    threshold = top_score * 0.8
                    matching_products = results
                    print(f" -> Found {len(results)} match(es) with Strict Search")
                    break

            # 2. Relaxed Search (main-category)

            if not matching_products and main_cat_hints:
                query = {"$text": {"$search": full_search_query}, "main_category": {"$in": main_cat_hints}, "stock_status": "In Stock"}
                # if ingredient_name == "Basmati Rice":
                #     print(query)
                results = list(products_collection.find(query, {'score': {'$meta': 'textScore'}}).sort([('score', {'$meta': 'textScore'}), ('rating', -1)]))
                if results:
                    top_score = results[0]['score']
                    threshold = top_score * 0.8
                    matching_products = results
                    print(f"  -> Found {len(results)} match(es) with Relaxed Search.")
                    break

            if not matching_products:
                not_found_ingredients.append(f"{ingredient_name} ({required_quantity})")
                continue
        
        
        # --- After all search attempts, proceed with the results ---
        if not matching_products:
            print(f'-> No products found for ingredient: {ingredient_name}')
            not_found_ingredients.append(f'{ingredient_name} ({required_quantity})')
            continue

        # --- Quantity Matching Logic ---
        required_quantity = normalize_quantity_to_grams(required_quantity)
        best_match_product = None

        if required_quantity:
            req_value, req_unit = required_quantity
            print(f"  -> Normalized requirement: {req_value} {req_unit}")

            if req_unit == 'g':
                # Find the FIRST product in the RELEVANCE-SORTED list that meets the quantity needs.
                all_available_products = []
                for prod in matching_products:
                    available_qty = normalize_quantity_to_grams(prod.get("quantity", ""))
                    if available_qty and available_qty[1] == 'g' and available_qty[0] >= req_value and prod.get("score",0) >= threshold:
                        all_available_products.append((prod, available_qty[0]))
                if all_available_products:
                    if optimization_mode == "Price Focused":
                        print("Entered Price-Focused")
                        all_available_products.sort(key=lambda x: x[0].get("price", float('inf')))
                    else:
                        all_available_products.sort(key=lambda x: x[1])
                    best_match_product = all_available_products[0][0]        


            elif req_unit == 'pcs':
                all_available_products = []
                for prod in matching_products:
                    available_qty = normalize_quantity_to_grams(prod.get("quantity", ""))
                    if available_qty and available_qty[1] == 'g' and available_qty[0] >= req_value and prod.get("score",0) >= threshold:
                        all_available_products.append((prod, available_qty[0]))
                if all_available_products:
                    if optimization_mode == "Price Focused":
                        print("Entered Price-Focused")
                        all_available_products.sort(key=lambda x: x[0].get("price", float('inf')))
                    else:
                        all_available_products.sort(key=lambda x: x[1])
                    best_match_product = all_available_products[0][0]
        # print(f"BEST: {best_match_product}")
        # if ingredient_name == "Mozzarella Cheese":
        #     print(len(matching_products))

        # for product in matching_products:
        #     if product.get("stock_status","").lower() != "in stock":
        #         matching_products.remove(product)
        # if ingredient_name == "Mozzarella Cheese":
        #     print(len(matching_products))
        # if search_term == 'Ghee':
        #     print(all_available_products)

        if not best_match_product:
            best_match_product = matching_products[0]


        
        print(f"  -> FINAL MAPPED PRODUCT: '{best_match_product['product_name']}'")
        final_product_list.append(best_match_product)
            
    return final_product_list, not_found_ingredients



            