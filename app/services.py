from .repositories import ITaskRepository
from .models import TaskCreate
from fastapi import HTTPException

class TaskService:
    def __init__(self, repository: ITaskRepository):
        self.repository = repository

    def get_tasks(self):
        """ดึงรายการ Task ทั้งหมด"""
        return self.repository.get_all()

    def create_task(self, task_in: TaskCreate):
        """สร้าง Task ใหม่ พร้อมเช็คชื่อซ้ำ (Challenge 2)"""
        # 1. เช็คก่อนว่าในระบบมี Task ชื่อนี้หรือยัง (ห้ามเขียน Logic นี้ใน Route)
        existing_task = self.repository.get_by_title(task_in.title)
        
        # 2. ถ้ามีอยู่แล้ว ให้ Raise Error ตามโจทย์สั่ง
        if existing_task:
            raise HTTPException(status_code=400, detail="ชื่อ Task นี้มีอยู่แล้วครับ")
            
        # 3. ถ้าไม่ซ้ำ ถึงจะสั่งให้ Repository สร้างงานใหม่
        return self.repository.create(task_in)

    def mark_as_complete(self, task_id: int):
        """เปลี่ยนสถานะงานเป็นเสร็จสิ้น (Challenge 1)"""
        # เตรียมข้อมูลที่จะอัพเดท
        update_data = {"completed": True}
        
        # สั่ง Repository ให้ทำการ update ข้อมูล
        updated_task = self.repository.update(task_id, update_data)
        
        return updated_task