from sqlalchemy import Column, Integer, String, Text, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(100), nullable=True, index=True)  # ID da API externa
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="todo", nullable=False)  # todo, doing, done
    priority = Column(String(50), default="medium", nullable=False)  # low, medium, high
    due_date = Column(DateTime, nullable=True)
    tags = Column(Text, nullable=True)  # JSON string or CSV
    estimated_minutes = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

# Índices para performance
Index('idx_task_status', Task.status)
Index('idx_task_due_date', Task.due_date)
