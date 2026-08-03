# ============================================
# MODULES & IMPORTS - A Guide for JS Developers
# ============================================

# Run this file: python 03_modules_imports.py


# ---- 1. IMPORTING MODULES (like require/import in JS) ----

# Import entire module (like: const math = require('math'))
import math
print(math.sqrt(16))   # 4.0
print(math.pi)         # 3.14159...

# Import specific things (like: import { sqrt, pi } from 'math')
from math import sqrt, pi
print(sqrt(25))   # 5.0 — no need for math.sqrt()
print(pi)         # 3.14159...

# Import with alias (like: import * as dt from 'datetime')
import datetime as dt
now = dt.datetime.now()
print(now)

# Import everything (like: import * from 'math') — NOT recommended
# from math import *


# ---- 2. COMMON BUILT-IN MODULES (= Node.js built-in modules) ----

# os — like Node's 'os' and 'path' modules
import os

print(os.getcwd())              # Current directory (like process.cwd())
print(os.path.exists("01_basics.py"))  # Check if file exists
print(os.path.join("folder", "file.txt"))  # Path joining (like path.join())
# os.listdir(".")               # List directory contents (like fs.readdirSync)
# os.environ.get("HOME")        # Env variables (like process.env.HOME)

# sys — like Node's 'process'
import sys
print(sys.version)             # Python version
print(sys.platform)            # 'win32', 'linux', 'darwin'
# sys.argv                     # Command line args (like process.argv)
# sys.exit(0)                  # Exit program (like process.exit())

# json — like JSON in JS (but needs import)
import json

# Object to JSON string (like JSON.stringify)
person = {"name": "John", "age": 30, "skills": ["Python", "JS"]}
json_string = json.dumps(person, indent=2)
print(json_string)

# JSON string to object (like JSON.parse)
parsed = json.loads(json_string)
print(parsed["name"])  # "John"

# random — no JS equivalent (JS uses Math.random())
import random
print(random.randint(1, 10))       # Random int between 1-10
print(random.choice(["a", "b", "c"]))  # Random pick from list
print(random.random())             # Float between 0-1 (like Math.random())

numbers = [1, 2, 3, 4, 5]
random.shuffle(numbers)            # Shuffle in-place
print(numbers)


# ---- 3. CREATING YOUR OWN MODULES ----
# In JS: you export from a file and import in another
# In Python: every .py file is automatically a module!

# Let's create and use a helper module
# (We'll create the file below, then import it)

# --- helper.py would contain: ---
def greet(name):
    return f"Hello, {name}!"

PI = 3.14159

class Calculator:
    @staticmethod
    def add(a, b):
        return a + b

# --- Then in this file: ---
from helper import greet, PI, Calculator
print(greet("Pera"))
print(Calculator.add(5, 3))


# ---- 4. PACKAGES (= npm packages / node_modules) ----
# pip = npm
# pip install package_name    =   npm install package_name
# pip uninstall package_name  =   npm uninstall package_name
# pip list                    =   npm list
# pip freeze                  =   npm list --depth=0
# requirements.txt            =   package.json dependencies
# pip install -r requirements.txt = npm install

# Virtual environments (= isolated node_modules per project)
# python -m venv venv         — Create virtual environment
# source venv/bin/activate    — Activate (Linux/Mac)
# venv\Scripts\activate       — Activate (Windows)
# deactivate                  — Deactivate

# pip freeze > requirements.txt  — Save dependencies (like package-lock.json)


# ---- 5. __name__ == "__main__" (no JS equivalent) ----
# This is Python's way of knowing if a file is run directly
# or imported as a module

def main():
    print("This file was run directly!")

# In JS, there's no built-in way to check this
# In Python, this is the standard pattern:
if __name__ == "__main__":
    main()
    # Code here only runs when you do: python 03_modules_imports.py
    # NOT when another file does: import 03_modules_imports


# ---- 6. PACKAGE STRUCTURE ----
# In JS: folders with index.js
# In Python: folders with __init__.py

# my_package/
# ├── __init__.py        (= index.js — makes it a package)
# ├── module_a.py
# ├── module_b.py
# └── sub_package/
#     ├── __init__.py
#     └── module_c.py

# Imports would look like:
# from my_package import module_a
# from my_package.module_b import some_function
# from my_package.sub_package.module_c import SomeClass


# ---- 7. USEFUL STANDARD LIBRARY MODULES ----

# collections — extra data structures
from collections import Counter, defaultdict

# Counter — count occurrences (super useful!)
words = ["apple", "banana", "apple", "cherry", "banana", "apple"]
word_count = Counter(words)
print(word_count)                # Counter({'apple': 3, 'banana': 2, 'cherry': 1})
print(word_count.most_common(2)) # [('apple', 3), ('banana', 2)]

# defaultdict — dict that auto-creates missing keys
dd = defaultdict(list)  # Missing keys auto-create empty lists
dd["fruits"].append("apple")
dd["fruits"].append("banana")
dd["vegs"].append("carrot")
print(dict(dd))  # {'fruits': ['apple', 'banana'], 'vegs': ['carrot']}

# itertools — iteration utilities
from itertools import chain, combinations

# chain — combine multiple iterables (like [...arr1, ...arr2] spread)
combined = list(chain([1, 2], [3, 4], [5, 6]))
print(combined)  # [1, 2, 3, 4, 5, 6]

# combinations
combos = list(combinations([1, 2, 3], 2))
print(combos)  # [(1, 2), (1, 3), (2, 3)]

# functools — functional programming tools
from functools import reduce

# reduce — same as JS Array.reduce()
total = reduce(lambda acc, x: acc + x, [1, 2, 3, 4, 5])
print(total)  # 15

# pathlib — modern path handling (better than os.path)
from pathlib import Path

current = Path(".")
print(list(current.glob("*.py")))  # All .py files in current dir

# Create path objects
config = Path.home() / ".config" / "myapp"  # Path joining with /
config.mkdir(parents=True, exist_ok=True)    # Like mkdir -p


# ---- 8. TYPE HINTS (like TypeScript annotations) ----
# Python is dynamically typed, but you can add hints
# These are NOT enforced at runtime — just for documentation & IDE support

def add(a: int, b: int) -> int:
    return a + b

def greet_user(name: str, times: int = 1) -> list[str]:
    return [f"Hello, {name}!" for _ in range(times)]

# Complex types
from typing import Optional, Union

def find_user(user_id: int) -> Optional[dict]:  # Can return dict or None
    if user_id == 1:
        return {"name": "John"}
    return None

def process(data: Union[str, int]) -> str:  # Accepts str or int
    return str(data)

# Modern syntax (Python 3.10+) — cleaner, like TS
def find_user_v2(user_id: int) -> dict | None:   # dict or None
    pass

def process_v2(data: str | int) -> str:          # str or int
    pass

print(add(5, 3))
print(greet_user("Pera", 2))
print(find_user(1))


print("\n✅ You've covered Modules & Imports! Next up: File I/O & Async")
