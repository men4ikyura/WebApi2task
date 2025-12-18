from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from database import init_db, get_db
from routers import tasks, websocket
from background import fetch_and_add, run_periodic
from sqlalchemy.ext.asyncio import AsyncSession

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(websocket.router, prefix="/ws")


@app.on_event("startup")
async def startup_event():
    await init_db()
    asyncio.create_task(run_periodic())


@app.post("/task-generator/run")
async def force_run_generator():
    asyncio.create_task(fetch_and_add())
    return {"status": "Background task started"}
