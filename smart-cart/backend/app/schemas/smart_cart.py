from pydantic import BaseModel
from typing import Optional, List
from .product import Product as ProductSchema


class DishRequest(BaseModel):
    dish_query: str
    user_location: Optional[str] = "Chennai, India"
    optimization_mode: str = "Brand Preference"  # Options: "Brand Preference", "Price Focused"

class Ingredient(BaseModel):
    ingredient_name: str
    quantity: str

class MappingTestResponse(BaseModel):
    matched_products: List[ProductSchema]
    not_found_ingredients: List[str]

class SmartCartResponse(BaseModel):
    final_cart: List[ProductSchema]
    not_found_ingredients: List[str]
    total_price: float

# class SmartCartHistoryResponse(BaseModel):
#     user_id: int
#     past_carts: List[SmartCartResponse]

# class BrandPreferenceRequest(BaseModel):
#     user_id: int
#     products: List[ProductSchema]