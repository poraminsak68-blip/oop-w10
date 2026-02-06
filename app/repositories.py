from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy.orm import Session
from . import models_orm
from .models import Task, TaskCreate

# 1. Interface: กำหนด "กฎ" ว่า Repository ทุกตัวต้องทำอะไรได้บ้าง
class ITaskRepository(ABC):

    @abstractmethod
    def get_all(self) -> List[Task]:
        pass

    @abstractmethod
    def create(self, task: TaskCreate) -> Task:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> Optional[Task]:
        pass

    @abstractmethod
    def update(self, id: int, task_data: dict) -> Optional[Task]:
        pass

    @abstractmethod
    def get_by_title(self, title: str) -> Optional[Task]:
        pass


# 2. InMemory: สำหรับเก็บข้อมูลชั่วคราวในตัวแปร List
class InMemoryTaskRepository(ITaskRepository):
    def __init__(self):
        self.tasks = []
        self.current_id = 1

    def get_all(self) -> List[Task]:
        return self.tasks

    def create(self, task_in: TaskCreate) -> Task:
        task = Task(id=self.current_id, **task_in.model_dump())
        self.tasks.append(task)
        self.current_id += 1
        return task

    def get_by_id(self, id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == id:
                return task
        return None

    def update(self, id: int, task_data: dict) -> Optional[Task]:
        task = self.get_by_id(id)
        if task:
            for key, value in task_data.items():
                setattr(task, key, value)
            return task
        return None

    def get_by_title(self, title: str) -> Optional[Task]:
        for task in self.tasks:
            if task.title == title:
                return task
        return None


# 3. SQL: สำหรับเชื่อมต่อกับ Database จริง (FastAPI ใช้ตัวนี้รัน)
class SqlTaskRepository(ITaskRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Task]:
        return self.db.query(models_orm.TaskORM).all()

    def create(self, task_in: TaskCreate) -> Task:
        db_task = models_orm.TaskORM(**task_in.model_dump())
        self.db.add(db_task)
        self.db.commit()
        self.db.refresh(db_task)
        return db_task

    def get_by_id(self, id: int) -> Optional[Task]:
        return self.db.query(models_orm.TaskORM).filter(models_orm.TaskORM.id == id).first()

    def update(self, id: int, task_data: dict) -> Optional[Task]:
        db_task = self.get_by_id(id)
        if db_task:
            for key, value in task_data.items():
                setattr(db_task, key, value)
            self.db.commit()
            self.db.refresh(db_task)
        return db_task
    
    def get_by_title(self, title: str) -> Optional[Task]:
        return self.db.query(models_orm.TaskORM).filter(models_orm.TaskORM.title == title).first()