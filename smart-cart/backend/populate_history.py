from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.purchase_history import PurchaseHistory
from app.models.user import User

# Sample data simulating two users with different brand preferences
SAMPLE_PURCHASES = {
    1: [ # User 1 prefers Amul and Aashirvaad
        {"product_name": "Amul Butter", "brand": "Amul", "main_category": "Dairy, Bread & Eggs", "sub_category": "Butter"},
        {"product_name": "Amul Gold Milk", "brand": "Amul", "main_category": "Dairy, Bread & Eggs", "sub_category": "Milk"},
        {"product_name": "Aashirvaad Select Atta", "brand": "Aashirvaad", "main_category": "Atta, Rice, Oil & Dals", "sub_category": "Atta"},
        {"product_name": "Aashirvaad Chilli Powder", "brand": "Aashirvaad", "main_category": "Masala & Dry Fruits", "sub_category": "Powders & Pastes"},
    ],
    2: [ # User 2 prefers Britannia and Tata
        {"product_name": "Britannia Butter", "brand": "Britannia", "main_category": "Dairy, Bread & Eggs", "sub_category": "Butter"},
        {"product_name": "Tata Sampann Toor Dal", "brand": "Tata", "main_category": "Atta, Rice, Oil & Dals", "sub_category": "Dals & Pulses"},
        {"product_name": "Tata Salt", "brand": "Tata", "main_category": "Masala & Dry Fruits", "sub_category": "Powders & Pastes"},
    ]
}

def populate_sample_history(db: Session):
    print("Populating sample purchase history...")
    
    # Clear existing sample history to avoid duplicates
    db.query(PurchaseHistory).delete()
    db.commit()

    # Create dummy users if they don't exist
    for user_id in SAMPLE_PURCHASES.keys():
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            # We use a placeholder mobile number for these dummy users
            dummy_user = User(user_id=user_id, mobile_number=f"+91000000000{user_id}")
            db.add(dummy_user)
            db.commit()

    # Add the sample purchases
    for user_id, purchases in SAMPLE_PURCHASES.items():
        for item in purchases:
            history_entry = PurchaseHistory(
                user_id=user_id,
                product_name=item["product_name"],
                brand=item["brand"],
                main_category=item["main_category"],
                sub_category=item["sub_category"]
            )
            db.add(history_entry)
            
    db.commit()
    print("Sample purchase history populated successfully.")

if __name__ == "__main__":
    db = SessionLocal()
    populate_sample_history(db)
    db.close()