from fastapi import APIRouter, Depends, HTTPException, status
import json
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from crud import get_tasks, get_task, create_task, update_task, delete_task
from schemas import Task, TaskCreate, TaskUpdate
from websocket_manager import manager
from models import Task as TaskModel

router = APIRouter()


@router.get("/", response_model=list[Task])
async def read_tasks(db: AsyncSession = Depends(get_db)):
    tasks = await get_tasks(db)
    return tasks


@router.get("/{task_id}", response_model=Task)
async def read_task(task_id: int, db: AsyncSession = Depends(get_db)):
    task = await get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    new_task = await create_task(db, task)
    await manager.broadcast(json.dumps({"action": "created", "task": new_task.as_dict()}))
    return new_task


@router.patch("/{task_id}", response_model=Task)
async def partial_update(task_id: int, task_update: TaskUpdate, db: AsyncSession = Depends(get_db)):
    updated_task = await update_task(db, task_id, task_update)
    if updated_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    await manager.broadcast(json.dumps({"action": "updated", "task": updated_task.as_dict()}))
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(task_id: int, db: AsyncSession = Depends(get_db)):
    success = await delete_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    await manager.broadcast(json.dumps({"action": "deleted", "task_id": task_id}))
    return None
