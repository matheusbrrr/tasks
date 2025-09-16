from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, date
from typing import List, Optional
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate, TaskFilter

def get_task(db: Session, task_id: int) -> Optional[Task]:
    return db.query(Task).filter(Task.id == task_id).first()

def get_tasks(db: Session, filters: TaskFilter, skip: int = 0, limit: int = 100) -> List[Task]:
    query = db.query(Task)
    
    # Apply filters
    if filters.status:
        query = query.filter(Task.status == filters.status)
    
    if filters.priority:
        query = query.filter(Task.priority == filters.priority)
    
    if filters.due_date:
        try:
            filter_date = datetime.strptime(filters.due_date, "%Y-%m-%d").date()
            query = query.filter(Task.due_date.cast(date) == filter_date)
        except ValueError:
            pass
    
    if filters.overdue:
        today = datetime.now().date()
        query = query.filter(
            and_(
                Task.due_date < today,
                Task.status != "done"
            )
        )
    
    # Por padrão mostra apenas tarefas locais (sem external_id)
    # Se external_only=True, mostra apenas externas
    if filters.external_only:
        query = query.filter(Task.external_id.is_not(None))
    else:
        query = query.filter(Task.external_id.is_(None))
    
    if filters.q:
        search_term = f"%{filters.q}%"
        query = query.filter(
            or_(
                Task.title.ilike(search_term),
                Task.description.ilike(search_term),
                Task.tags.ilike(search_term)
            )
        )
    
    return query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()

def create_task(db: Session, task: TaskCreate) -> Task:
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

def update_task(db: Session, task_id: int, task_update: TaskUpdate) -> Optional[Task]:
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if db_task:
        update_data = task_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_task, field, value)
        db.commit()
        db.refresh(db_task)
    return db_task

def delete_task(db: Session, task_id: int) -> bool:
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if db_task:
        db.delete(db_task)
        db.commit()
        return True
    return False

def get_reminder_tasks(db: Session) -> List[Task]:
    """Get tasks for today and overdue tasks"""
    today = date.today()
    return db.query(Task).filter(
        and_(
            Task.status != "done",
            or_(
                Task.due_date.cast(date) == today,
                Task.due_date.cast(date) < today
            )
        )
    ).order_by(Task.due_date.asc()).all()
