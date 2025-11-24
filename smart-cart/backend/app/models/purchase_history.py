from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.db.base import Base
from datetime import datetime, timezone

class PurchaseHistory(Base):
    __tablename__ = "purchase_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    
    # We will store a denormalized snapshot of the product at the time of purchase
    product_name = Column(String, nullable=False)
    brand = Column(String)
    main_category = Column(String)
    sub_category = Column(String)
    
    purchased_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))