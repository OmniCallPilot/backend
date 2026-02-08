from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Column, String

from models.base import BaseModel


class Mission(BaseModel, table=True):
    """Mission model for swarm orchestration"""
    __tablename__ = "missions"
    
    mission_uuid: Optional[str] = Field(default=None, index=True, unique=True)  # UUID string for linking with CallInstance
    user_id: str = Field(index=True)
    status: str = Field(default="pending")  # pending, in_progress, completed, failed, cancelled
    final_match_id: Optional[int] = Field(default=None, foreign_key="call_instances.id")  # Best match call instance
    total_calls: int = Field(default=0)  # Total number of calls in this mission
    completed_calls: int = Field(default=0)  # Number of completed calls
    mission_metadata: Optional[str] = Field(default=None, alias="metadata", sa_column=Column("metadata", String))  # JSON string for additional mission data
