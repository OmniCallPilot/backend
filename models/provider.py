from typing import Optional
from sqlmodel import SQLModel, Field

from models.base import BaseModel


class Provider(BaseModel, table=True):
    """Provider database model"""
    __tablename__ = "providers"
    
    name: str
    phone: str = Field(unique=True, index=True)
    email: Optional[str] = None
    rating: float = Field(default=0.0)
    total_calls: int = Field(default=0)
    is_active: bool = Field(default=True)
