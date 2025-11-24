from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Get current logged-in user's profile.
    """
    return current_user

@router.put("/me", response_model=UserResponse)
def update_users_me(
    *,
    db: Session = Depends(get_db),
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update current logged-in user's profile (name and address).
    """
    current_user.name = user_update.name
    current_user.address = user_update.address
    current_user.is_new_user = False # Mark onboarding as complete
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user