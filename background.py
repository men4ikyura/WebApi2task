import asyncio
import json
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal
from models import Task
from schemas import TaskCreate
from crud import create_task
from websocket_manager import manager


async def fetch_and_add():
    async with AsyncSessionLocal() as db:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get("https://jsonplaceholder.typicode.com/todos?_limit=3")
                todos = response.json()
                for todo in todos:
                    task_create = TaskCreate(
                        title=f"External: {todo['title']}",
                        description=todo['title'],
                        completed=bool(todo['completed'])
                    )
                    new_task = await create_task(db, task_create)
                    await manager.broadcast(json.dumps({"action": "created", "task": new_task.as_dict()}))
            except Exception as e:
                print(f"Error in fetch_and_add: {e}")


async def run_periodic():
    while True:
        await fetch_and_add()
        await asyncio.sleep(5)
