from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.crud import get_task, get_tasks, create_task, update_task, delete_task
from app.schemas import TaskResponse, TaskCreate, TaskUpdate, TaskFilter

router = APIRouter()

@router.get("/tasks", response_model=List[TaskResponse])
def list_tasks(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    due_date: Optional[str] = Query(None, description="Format: YYYY-MM-DD"),
    overdue: Optional[bool] = Query(None),
    external_only: Optional[bool] = Query(None, description="Show only external tasks"),
    q: Optional[str] = Query(None, description="Search term"),
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=5000),
    db: Session = Depends(get_db)
):
    """List tasks with optional filters"""
    filters = TaskFilter(
        status=status,
        priority=priority,
        due_date=due_date,
        overdue=overdue,
        external_only=external_only,
        q=q
    )
    tasks = get_tasks(db, filters, skip, limit)
    return tasks

@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task_detail(task_id: int, db: Session = Depends(get_db)):
    """Get task details by ID"""
    task = get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.post("/tasks", response_model=TaskResponse)
def create_new_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task"""
    return create_task(db, task)

@router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_existing_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    """Update an existing task"""
    task = update_task(db, task_id, task_update)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.delete("/tasks/{task_id}")
def delete_existing_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task"""
    if not delete_task(db, task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}
