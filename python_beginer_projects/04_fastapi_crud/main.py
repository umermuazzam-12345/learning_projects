"""
Project 4: FastAPI CRUD with Pydantic Validation
==================================================
Learn: FastAPI (modern async framework), type hints, Pydantic models, auto-docs
Python equivalent of: Express + Zod/Joi validation + Swagger auto-generation

Setup: pip install fastapi uvicorn
Run:   uvicorn main:app --reload
Docs:  http://127.0.0.1:8000/docs  (auto-generated Swagger UI - this is amazing!)

FastAPI is the modern Python web framework. It's like Express but with:
- Built-in request validation (like Zod in TypeScript)
- Auto-generated API docs (like Swagger, but automatic!)
- Async support (like async/await in Node.js)
- Type hints everywhere (like TypeScript for Python)
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

app = FastAPI(
    title="Task Manager API",
    description="A simple CRUD API built with FastAPI",
    version="1.0.0",
)


# Pydantic models = like TypeScript interfaces + Zod validation combined
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = None
    priority: Optional[str] = Field(default=None, pattern="^(low|medium|high)$")
    completed: Optional[bool] = None


class Task(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    completed: bool
    created_at: str


# In-memory storage
tasks: list[Task] = [
    Task(
        id=1,
        title="Learn FastAPI",
        description="Build a CRUD app with FastAPI",
        priority="high",
        completed=False,
        created_at=datetime.now().isoformat(),
    ),
]
next_id = 2


@app.get("/")
def root():
    return {
        "message": "Task Manager API",
        "tip": "Visit /docs for interactive API documentation!",
    }


@app.get("/tasks", response_model=list[Task])
def get_tasks(
    completed: Optional[bool] = None,
    priority: Optional[str] = None,
):
    """
    Get all tasks with optional filters.
    Query params work like ?completed=true&priority=high in Express.
    """
    result = tasks

    if completed is not None:
        result = [t for t in result if t.completed == completed]
    if priority is not None:
        result = [t for t in result if t.priority == priority]

    return result


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    """Get a single task by ID."""
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        # HTTPException is like res.status(404).json({error: ...}) in Express
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_data: TaskCreate):
    """
    Create a new task.
    FastAPI automatically validates the request body against TaskCreate model.
    No need for manual validation like in Express!
    """
    global next_id
    task = Task(
        id=next_id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        completed=False,
        created_at=datetime.now().isoformat(),
    )
    tasks.append(task)
    next_id += 1
    return task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_data: TaskUpdate):
    """Update a task. Only provided fields are updated (partial update)."""
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    idx = tasks.index(task)
    update_dict = task_data.model_dump(exclude_unset=True)
    updated_task = task.model_copy(update=update_dict)
    tasks[idx] = updated_task
    return updated_task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Delete a task by ID."""
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    tasks.remove(task)
    return {"message": f"Task '{task.title}' deleted"}


@app.get("/tasks/stats/summary")
def get_stats():
    """Get task statistics - demonstrates Python's built-in functions."""
    total = len(tasks)
    completed = sum(1 for t in tasks if t.completed)
    by_priority = {}
    for t in tasks:
        by_priority[t.priority] = by_priority.get(t.priority, 0) + 1

    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
        "by_priority": by_priority,
    }
