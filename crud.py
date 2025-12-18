from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models import Task
from schemas import TaskCreate, TaskUpdate


async def get_tasks(db: AsyncSession):
    stmt = select(Task)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_task(db: AsyncSession, task_id: int):
    stmt = select(Task).where(Task.id == task_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_task(db: AsyncSession, task: TaskCreate):
    db_task = Task(**task.dict())
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task


async def update_task(db: AsyncSession, task_id: int, task_update: TaskUpdate):
    task = await get_task(db, task_id)
    if task:
        update_data = task_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        await db.commit()
        await db.refresh(task)
        return task
    return None


async def delete_task(db: AsyncSession, task_id: int):
    task = await get_task(db, task_id)
    if task:
        await db.delete(task)
        await db.commit()
        return True
    return False
