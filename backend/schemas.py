from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class TaskCreate(BaseModel):
    title: str
    description: str
    priority: str = 'medium'
    due_date: Optional[datetime] = None
    recurrence_pattern: Optional[str] = None
    tags: List[str] = []

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    recurrence_pattern: Optional[str] = None
    tags: Optional[List[str]] = None

class TagCreate(BaseModel):
    name: str
    color: str = '#3B82F6'
