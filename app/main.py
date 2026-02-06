from fastapi import FastAPI, Depends, HTTPException
from typing import List
from .models import Task, TaskCreate
from .repositories import InMemoryTaskRepository, ITaskRepository, SqlTaskRepository
from .services import TaskService
from .database import SessionLocal
from sqlalchemy.orm import Session
from .database import engine
from . import models_orm

models_orm.Base.metadata.create_all(bind=engine)
app = FastAPI()

# Singleton Repository Instance
task_repo = InMemoryTaskRepository()


def get_db():
    db = SessionLocal()  # เปิดประตูบ้านของจริงแล้ว
    try:
        yield db
    finally:
        db.close()  # ปิดประตูทุกครั้งหลังใช้งานเสร็จ


def get_task_service(db: Session = Depends(get_db)):
    repo = SqlTaskRepository(db)
    return TaskService(repo)


@app.get("/tasks", response_model=List[Task])
def read_tasks(service: TaskService = Depends(get_task_service)):
    return service.get_tasks()


@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate, service: TaskService = Depends(get_task_service)):
    return service.create_task(task)

@app.put("/tasks/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(get_db)):
    # สร้างเครื่องมือ (Repository + Service)
    repo = SqlTaskRepository(db)
    service = TaskService(repo)
    
    # สั่งงาน Service
    updated_task = service.mark_as_complete(task_id)
    
    if not updated_task:
        raise HTTPException(status_code=404, detail="ไม่เจอ Task นี้ครับ")
    
    return updated_task

@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    repo = SqlTaskRepository(db)
    service = TaskService(repo)
    # logic การเช็คชื่อซ้ำจะทำงานอยู่ข้างใน service.create_task ตัวนี้
    return service.create_task(task)

@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    repo = SqlTaskRepository(db)
    service = TaskService(repo)
    # Logic การเช็คชื่อซ้ำจะถูกรันอยู่ข้างในเมธอดนี้โดยอัตโนมัติ
    return service.create_task(task)