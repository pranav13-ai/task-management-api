"""RESTful task management API built with FastAPI."""

from enum import Enum
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo


class Task(TaskCreate):
    id: int


app = FastAPI(title="Task Management API")
_tasks = {}
_next_id = 1


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(payload: TaskCreate):
    global _next_id
    task = Task(id=_next_id, **payload.model_dump())
    _tasks[_next_id] = task
    _next_id += 1
    return task


@app.get("/tasks", response_model=list[Task])
def list_tasks(status: Optional[TaskStatus] = None):
    tasks = list(_tasks.values())
    if status is not None:
        tasks = [task for task in tasks if task.status == status]
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return _tasks[task_id]


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskCreate):
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    task = Task(id=task_id, **payload.model_dump())
    _tasks[task_id] = task
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del _tasks[task_id]
