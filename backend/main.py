from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, or_
from models import Task, Tag, TaskTag, Reminder
from schemas import TaskCreate, TaskUpdate, TagCreate
from auth import verify_jwt, enforce_ownership
from database import init_db, get_session
from dapr_client import dapr_client
from recurrence import RecurrenceHandler
from typing import Optional, List

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

# Task endpoints with advanced features
@app.get("/api/{user_id}/tasks")
def get_tasks(
    user_id: str,
    priority: Optional[str] = None,
    tags: Optional[str] = None,
    search: Optional[str] = None,
    completed: Optional[bool] = None,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    query = select(Task).where(Task.user_id == user_id)
    
    if priority:
        query = query.where(Task.priority == priority)
    if completed is not None:
        query = query.where(Task.completed == completed)
    if search:
        query = query.where(or_(
            Task.title.contains(search),
            Task.description.contains(search)
        ))
    
    tasks = session.exec(query).all()
    
    # Filter by tags if provided
    if tags:
        tag_list = tags.split(',')
        filtered_tasks = []
        for task in tasks:
            task_tags = session.exec(
                select(Tag).join(TaskTag).where(TaskTag.task_id == task.id)
            ).all()
            task_tag_names = [t.name for t in task_tags]
            if any(tag in task_tag_names for tag in tag_list):
                filtered_tasks.append(task)
        tasks = filtered_tasks
    
    return tasks

@app.post("/api/{user_id}/tasks")
async def create_task(
    user_id: str,
    task: TaskCreate,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    
    # Calculate next occurrence for recurring tasks
    next_occurrence = None
    if task.recurrence_pattern:
        next_occurrence = RecurrenceHandler.calculate_next_occurrence(
            task.recurrence_pattern,
            task.due_date or datetime.utcnow()
        )
    
    db_task = Task(
        user_id=user_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        due_date=task.due_date,
        recurrence_pattern=task.recurrence_pattern,
        next_occurrence=next_occurrence
    )
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    
    # Add tags
    for tag_name in task.tags:
        tag = session.exec(select(Tag).where(Tag.user_id == user_id, Tag.name == tag_name)).first()
        if not tag:
            tag = Tag(user_id=user_id, name=tag_name)
            session.add(tag)
            session.commit()
            session.refresh(tag)
        
        task_tag = TaskTag(task_id=db_task.id, tag_id=tag.id)
        session.add(task_tag)
    
    session.commit()
    
    # Publish event to Dapr
    await dapr_client.publish_event("tasks.created", {
        "task_id": db_task.id,
        "user_id": user_id,
        "title": db_task.title,
        "priority": db_task.priority,
        "due_date": db_task.due_date.isoformat() if db_task.due_date else None
    })
    
    return db_task

@app.put("/api/{user_id}/tasks/{id}")
async def update_task(
    user_id: str,
    id: int,
    task: TaskUpdate,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    db_task = session.get(Task, id)
    if not db_task or db_task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task.title is not None:
        db_task.title = task.title
    if task.description is not None:
        db_task.description = task.description
    if task.completed is not None:
        db_task.completed = task.completed
    if task.priority is not None:
        db_task.priority = task.priority
    if task.due_date is not None:
        db_task.due_date = task.due_date
    if task.recurrence_pattern is not None:
        db_task.recurrence_pattern = task.recurrence_pattern
        db_task.next_occurrence = RecurrenceHandler.calculate_next_occurrence(
            task.recurrence_pattern,
            task.due_date or datetime.utcnow()
        )
    
    db_task.updated_at = datetime.utcnow()
    
    # Update tags
    if task.tags is not None:
        # Remove existing tags
        session.exec(select(TaskTag).where(TaskTag.task_id == id)).all()
        for tt in session.exec(select(TaskTag).where(TaskTag.task_id == id)).all():
            session.delete(tt)
        
        # Add new tags
        for tag_name in task.tags:
            tag = session.exec(select(Tag).where(Tag.user_id == user_id, Tag.name == tag_name)).first()
            if not tag:
                tag = Tag(user_id=user_id, name=tag_name)
                session.add(tag)
                session.commit()
                session.refresh(tag)
            
            task_tag = TaskTag(task_id=db_task.id, tag_id=tag.id)
            session.add(task_tag)
    
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    
    # Publish event
    await dapr_client.publish_event("tasks.updated", {
        "task_id": db_task.id,
        "user_id": user_id,
        "completed": db_task.completed
    })
    
    return db_task

@app.delete("/api/{user_id}/tasks/{id}")
async def delete_task(
    user_id: str,
    id: int,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    db_task = session.get(Task, id)
    if not db_task or db_task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    session.delete(db_task)
    session.commit()
    
    # Publish event
    await dapr_client.publish_event("tasks.deleted", {
        "task_id": id,
        "user_id": user_id
    })
    
    return {"ok": True}

@app.patch("/api/{user_id}/tasks/{id}/complete")
async def complete_task(
    user_id: str,
    id: int,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    db_task = session.get(Task, id)
    if not db_task or db_task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db_task.completed = True
    db_task.updated_at = datetime.utcnow()
    
    # Handle recurring tasks
    if db_task.recurrence_pattern and RecurrenceHandler.should_create_next_instance(db_task):
        # Create next instance
        next_task = Task(
            user_id=user_id,
            title=db_task.title,
            description=db_task.description,
            priority=db_task.priority,
            recurrence_pattern=db_task.recurrence_pattern,
            due_date=db_task.next_occurrence,
            next_occurrence=RecurrenceHandler.calculate_next_occurrence(
                db_task.recurrence_pattern,
                db_task.next_occurrence
            ),
            parent_task_id=db_task.id
        )
        session.add(next_task)
    
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    
    # Publish event
    await dapr_client.publish_event("tasks.completed", {
        "task_id": db_task.id,
        "user_id": user_id
    })
    
    return db_task

# Tag endpoints
@app.get("/api/{user_id}/tags")
def get_tags(
    user_id: str,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    tags = session.exec(select(Tag).where(Tag.user_id == user_id)).all()
    return tags

@app.post("/api/{user_id}/tags")
def create_tag(
    user_id: str,
    tag: TagCreate,
    token_user_id: str = Depends(verify_jwt),
    session: Session = Depends(get_session)
):
    enforce_ownership(token_user_id, user_id)
    db_tag = Tag(user_id=user_id, name=tag.name, color=tag.color)
    session.add(db_tag)
    session.commit()
    session.refresh(db_tag)
    return db_tag

# Dapr subscription endpoint
@app.get("/dapr/subscribe")
def subscribe():
    return [
        {
            "pubsubname": "pubsub",
            "topic": "reminders.due",
            "route": "/events/reminders"
        }
    ]

@app.post("/events/reminders")
async def handle_reminder(request: Request, session: Session = Depends(get_session)):
    data = await request.json()
    # Handle reminder logic here
    print(f"Reminder received: {data}")
    return {"success": True}

# Cron binding endpoint for checking reminders
@app.post("/cron/check-reminders")
async def check_reminders(session: Session = Depends(get_session)):
    """Check for due reminders and send notifications"""
    now = datetime.utcnow()
    reminders = session.exec(
        select(Reminder).where(
            Reminder.sent == False,
            Reminder.reminder_time <= now
        )
    ).all()
    
    for reminder in reminders:
        task = session.get(Task, reminder.task_id)
        if task:
            await dapr_client.publish_event("reminders.due", {
                "reminder_id": reminder.id,
                "task_id": task.id,
                "user_id": task.user_id,
                "title": task.title,
                "due_date": task.due_date.isoformat() if task.due_date else None
            })
            reminder.sent = True
            session.add(reminder)
    
    session.commit()
    return {"checked": len(reminders)}
