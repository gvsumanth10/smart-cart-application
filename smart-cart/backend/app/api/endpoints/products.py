from fastapi import APIRouter, HTTPException, status, Query, Path
from app.db.session import mongo_db # Import MongoDB client
from typing import List, Optional
from app.schemas.product import Product as ProductSchema # Keep Pantic schema
from bson import ObjectId # To convert string ID back to ObjectId for lookup
from bson.errors import InvalidId # To handle invalid ID format
from pymongo.errors import PyMongoError # To handle general DB errors


router = APIRouter()

# --- Endpoint 1: Get Products with Pagination (MongoDB) ---
@router.get("/products/", response_model=List[ProductSchema])
def read_products_mongo(skip: int = 0, limit: int = 20): # Default limit 20 for grid
    """
    Retrieve a paginated list of products from the MongoDB collection.
    """
    products_collection = mongo_db.get_collection("raw_products")
    try:
        results_cursor = products_collection.find().skip(skip).limit(limit)
        results = list(results_cursor)
        # Validate results against Pydantic schema
        validated_results = [ProductSchema.model_validate(res) for res in results]
        return validated_results
    except PyMongoError as e:
        print(f"Database error fetching products: {e}")
        raise HTTPException(status_code=500, detail="Error fetching products.")
    except Exception as e:
        print(f"Validation error fetching products: {e}")
        raise HTTPException(status_code=500, detail="Error processing product data.")

# --- Endpoint 2: Get Products by Main Category (MongoDB) ---
@router.get("/products/category/{main_category}", response_model=List[ProductSchema])
def read_products_by_main_category_mongo(
    main_category: str = Path(..., title="Main Category Name"),
    skip: int = 0,
    limit: int = 20
):
    """
    Retrieve products by main category from MongoDB with pagination.
    """
    products_collection = mongo_db.get_collection("raw_products")
    query = {"main_category": main_category}
    try:
        results_cursor = products_collection.find(query).skip(skip).limit(limit)
        results = list(results_cursor)
        if not results:
             # Return empty list is better for frontend than 404
             return []
        validated_results = [ProductSchema.model_validate(res) for res in results]
        return validated_results
    except PyMongoError as e:
        print(f"Database error fetching category '{main_category}': {e}")
        raise HTTPException(status_code=500, detail="Error fetching products by category.")
    except Exception as e:
        print(f"Validation error fetching category '{main_category}': {e}")
        raise HTTPException(status_code=500, detail="Error processing product data.")

# --- Endpoint 3: Get Product by ID (MongoDB) ---
@router.get("/products/{product_id}", response_model=ProductSchema)
def read_product_mongo(product_id: str = Path(..., title="MongoDB Product ID")):
    """
    Retrieve a single product by its MongoDB _id (as a string).
    """
    products_collection = mongo_db.get_collection("raw_products")
    try:
        # Convert the string ID back to ObjectId for MongoDB query
        obj_id = ObjectId(product_id)
    except InvalidId:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Product ID format.")

    try:
        result = products_collection.find_one({"_id": obj_id})
        if not result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        # Validate result against Pydantic schema
        validated_result = ProductSchema.model_validate(result)
        return validated_result
    except PyMongoError as e:
        print(f"Database error fetching product ID '{product_id}': {e}")
        raise HTTPException(status_code=500, detail="Error fetching product.")
    except Exception as e: # Catch Pydantic validation errors
        print(f"Validation error fetching product ID '{product_id}': {e}")
        raise HTTPException(status_code=500, detail="Error processing product data.")


# --- Endpoint 4: Get Products by Sub-Category (MongoDB) ---
@router.get("/products/sub-category/{sub_category}", response_model=List[ProductSchema])
def read_products_by_sub_category_mongo(
    sub_category: str = Path(..., title="Sub Category Name"),
    skip: int = 0,
    limit: int = 20
):
    """
    Retrieve products by sub-category from MongoDB with pagination.
    """
    products_collection = mongo_db.get_collection("raw_products")
    # Case-insensitive query for sub-category might be useful
    query = {"sub_category": {"$regex": f"^{sub_category}$", "$options": "i"}}
    # Or exact match: query = {"sub_category": sub_category}
    try:
        results_cursor = products_collection.find(query).skip(skip).limit(limit)
        results = list(results_cursor)
        if not results:
             return []
        validated_results = [ProductSchema.model_validate(res) for res in results]
        return validated_results
    except PyMongoError as e:
        print(f"Database error fetching sub-category '{sub_category}': {e}")
        raise HTTPException(status_code=500, detail="Error fetching products by sub-category.")
    except Exception as e:
        print(f"Validation error fetching sub-category '{sub_category}': {e}")
        raise HTTPException(status_code=500, detail="Error processing product data.")


# --- Endpoint 5: Search Products by Name (MongoDB - Already Correct) ---
@router.get("/search/", response_model=List[ProductSchema])
def search_products_mongo(query: str = Query(..., min_length=2)):
    """
    Search for products by name in the MongoDB collection using text index.
    """
    products_collection = mongo_db.get_collection("raw_products")
    try:
        results = list(products_collection.find(
            {"$text": {"$search": query}},
            {'score': {'$meta': 'textScore'}}
        ).sort([('score', {'$meta': 'textScore'})]).limit(10)) # Limit results

        if not results:
            return []

        validated_results = [ProductSchema.model_validate(res) for res in results]
        return validated_results
    except PyMongoError as e:
         print(f"Database error during search for '{query}': {e}")
         raise HTTPException(status_code=500, detail="Error during product search.")
    except Exception as e:
        print(f"Validation error during search for '{query}': {e}")
        raise HTTPException(status_code=500, detail="Error processing search results.")
