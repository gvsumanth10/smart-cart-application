from pydantic import BaseModel
from typing import Optional

class UserBase(BaseModel):
    mobile_number: str
    name: Optional[str] = None
    address: Optional[str] = None

class UserUpdate(BaseModel):
    name: str
    address: str

class UserResponse(UserBase):
    user_id: int
    is_active: bool

    class Config:
        from_attributes = True