from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Represents a single item within an order
class OrderItemSchema(BaseModel):
    product_id: str # MongoDB uses strings for _id
    product_name: str
    quantity: int = 1 # Assuming quantity 1 for now, can be enhanced later
    price_at_purchase: float
    brand: Optional[str] = None # Add brand (make Optional if it might be missing)
    sub_category: Optional[str] = None # Add sub_category (make Optional)

# Represents the data coming from the frontend when placing an order
class OrderCreateRequest(BaseModel):
    items: List[OrderItemSchema]
    total_amount: float

# Represents the structure of the order document stored in MongoDB
class OrderInDB(BaseModel):
    user_id: int
    order_status: str = "Confirmed"
    total_amount: float
    items: List[OrderItemSchema]
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True # Allows creating from ORM models if needed later
        # If you are storing _id from Mongo, you might need this:
        # populate_by_name = True
        # json_encoders = {ObjectId: str} # If you were using ObjectId type directly