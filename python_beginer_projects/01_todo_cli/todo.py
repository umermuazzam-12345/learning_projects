"""
Project 1: CLI Todo App
========================
Learn: File I/O, JSON handling, sys.argv, functions, dictionaries
Python equivalent of: A simple Node.js CLI script

Run: python todo.py add "Buy groceries"
     python todo.py list
     python todo.py done 1
     python todo.py delete 1
"""

import json
import sys
import os
from datetime import datetime

TODO_FILE = os.path.join(os.path.dirname(__file__), "todos.json")


def load_todos():
    """Load todos from JSON file (like fs.readFileSync + JSON.parse in Node)."""
    if not os.path.exists(TODO_FILE):
        return []
    with open(TODO_FILE, "r") as f:
        return json.load(f)


def save_todos(todos):
    """Save todos to JSON file (like fs.writeFileSync in Node)."""
    with open(TODO_FILE, "w") as f:
        json.dump(todos, f, indent=2)


def add_todo(task):
    todos = load_todos()
    todo = {
        "id": len(todos) + 1,
        "task": task,
        "done": False,
        "created_at": datetime.now().isoformat(),
    }
    todos.append(todo)
    save_todos(todos)
    print(f"Added: '{task}' (#{todo['id']})")


def list_todos():
    todos = load_todos()
    if not todos:
        print("No todos yet! Add one with: python todo.py add \"Your task\"")
        return

    print("\n Your Todos:")
    print("-" * 40)
    for todo in todos:
        status = "[x]" if todo["done"] else "[ ]"
        print(f"  {todo['id']}. {status} {todo['task']}")
    print()

    done_count = sum(1 for t in todos if t["done"])
    print(f"  {done_count}/{len(todos)} completed")


def mark_done(todo_id):
    todos = load_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            todo["done"] = True
            save_todos(todos)
            print(f"Marked done: '{todo['task']}'")
            return
    print(f"Todo #{todo_id} not found.")


def delete_todo(todo_id):
    todos = load_todos()
    original_len = len(todos)
    todos = [t for t in todos if t["id"] != todo_id]
    if len(todos) < original_len:
        save_todos(todos)
        print(f"Deleted todo #{todo_id}")
    else:
        print(f"Todo #{todo_id} not found.")


def print_help():
    print("""
Usage:
  python todo.py add "task"   - Add a new todo
  python todo.py list         - List all todos
  python todo.py done <id>    - Mark a todo as done
  python todo.py delete <id>  - Delete a todo
    """)


if __name__ == "__main__":
    # sys.argv is like process.argv in Node.js
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "add" and len(sys.argv) >= 3:
        add_todo(sys.argv[2])
    elif command == "list":
        list_todos()
    elif command == "done" and len(sys.argv) >= 3:
        mark_done(int(sys.argv[2]))
    elif command == "delete" and len(sys.argv) >= 3:
        delete_todo(int(sys.argv[2]))
    else:
        print_help()
