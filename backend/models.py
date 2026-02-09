from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship

class TaskTag(SQLModel, table=True):
    __tablename__ = "task_tags"
    
    task_id: int = Field(foreign_key="tasks.id", primary_key=True)
    tag_id: int = Field(foreign_key="tags.id", primary_key=True)

class Tag(SQLModel, table=True):
    __tablename__ = "tags"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    name: str
    color: str = Field(default='#3B82F6')
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Reminder(SQLModel, table=True):
    __tablename__ = "reminders"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id")
    reminder_time: datetime
    sent: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    title: str
    description: str
    completed: bool = Field(default=False)
    priority: str = Field(default='medium')
    due_date: Optional[datetime] = None
    recurrence_pattern: Optional[str] = None
    next_occurrence: Optional[datetime] = None
    parent_task_id: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
