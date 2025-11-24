from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import PyMongoError
from datetime import datetime, timezone

from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.order import OrderCreateRequest, OrderInDB, OrderItemSchema
from app.db.session import mongo_db # Import mongo_db client directly

router = APIRouter()

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreateRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Creates a new order in the MongoDB database for the logged-in user.
    """
    orders_collection = mongo_db.get_collection("orders")

    # Prepare the order document structure for MongoDB
    order_doc = OrderInDB(
        user_id=current_user.user_id,
        total_amount=order_data.total_amount,
        items=order_data.items,
        created_at=datetime.now(timezone.utc) # Ensure timezone aware datetime
    )

    try:
        # Insert the document into the 'orders' collection
        # Use model_dump() to convert Pydantic model to dict suitable for MongoDB
        result = orders_collection.insert_one(order_doc.model_dump())

        # You might want to return the created order ID or the full document
        # Fetching the inserted document requires another query:
        # created_order = orders_collection.find_one({"_id": result.inserted_id})
        # return created_order

        # For now, just confirm creation
        return {"message": "Order created successfully", "order_id": str(result.inserted_id)}

    except PyMongoError as e:
        print(f"Error creating order: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create order due to a database error."
        )
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred."
        )