# Python Beginner Projects

5 hands-on projects to learn Python, designed for developers coming from MERN stack.

## Projects

### 1. CLI Todo App (`01_todo_cli/`)
**Learn:** File I/O, JSON, sys.argv, functions, dictionaries
```bash
python 01_todo_cli/todo.py add "Learn Python"
python 01_todo_cli/todo.py list
python 01_todo_cli/todo.py done 1
```

### 2. Flask REST API (`02_flask_api/`)
**Learn:** Flask (Python's Express.js), routes, decorators, JSON APIs
```bash
pip install flask
python 02_flask_api/app.py
# Visit http://127.0.0.1:5000
```

### 3. Web Scraper (`03_web_scraper/`)
**Learn:** requests, BeautifulSoup, CSV writing, list comprehensions
```bash
pip install requests beautifulsoup4
python 03_web_scraper/scraper.py
```

### 4. FastAPI CRUD (`04_fastapi_crud/`)
**Learn:** FastAPI, Pydantic validation, type hints, auto-generated docs
```bash
pip install fastapi uvicorn
uvicorn 04_fastapi_crud.main:app --reload
# Visit http://127.0.0.1:8000/docs for Swagger UI
```

### 5. Automation Scripts (`05_automation_scripts/`)
**Learn:** pathlib, os, shutil, classes, regex, secrets module

```bash
# File organizer (dry run first, safe!)
python 05_automation_scripts/file_organizer.py ~/Downloads

# Password generator
python 05_automation_scripts/password_generator.py
```

## Quick Setup

```bash
pip install flask requests beautifulsoup4 fastapi uvicorn
```

## MERN to Python Cheat Sheet

| JavaScript/Node.js | Python |
|---|---|
| `const x = 5` | `x = 5` |
| `console.log()` | `print()` |
| `require()` / `import` | `import` |
| `array.map()` | list comprehension `[x for x in list]` |
| `array.filter()` | `[x for x in list if condition]` |
| `object.keys()` | `dict.keys()` |
| `JSON.parse()` | `json.loads()` |
| `JSON.stringify()` | `json.dumps()` |
| `fetch()` / `axios` | `requests.get()` |
| Express.js | Flask / FastAPI |
| `async/await` | `async/await` (same!) |
| `npm install` | `pip install` |
| `package.json` | `requirements.txt` |
| Zod / Joi | Pydantic |
| `process.argv` | `sys.argv` |
| Template literals `` `${}` `` | f-strings `f"{}"` |
