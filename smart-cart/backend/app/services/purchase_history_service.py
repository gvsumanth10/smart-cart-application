from sqlalchemy.orm import Session
from typing import List

from app.models.purchase_history import PurchaseHistory
from app.schemas.product import Product as ProductSchema

def add_products_to_history(db: Session, *, user_id: int, products: List[ProductSchema]):
    """
    Adds a list of purchased products to a user's history.
    """
    for product in products:
        history_entry = PurchaseHistory(
            user_id=user_id,
            product_name=product.product_name,
            brand=product.brand,
            main_category=product.main_category,
            sub_category=product.sub_category
        )
        db.add(history_entry)
    db.commit()

def get_purchase_history_for_user(db: Session, *, user_id: int) -> List[PurchaseHistory]:
    """
    Retrieves the entire purchase history for a given user.
    """
    return db.query(PurchaseHistory).filter(PurchaseHistory.user_id == user_id).all()