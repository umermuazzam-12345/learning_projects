"""
Module 1, Lesson 1: Python Essentials for MERN Developers
==========================================================
If you know JavaScript, you already know more Python than you think.
This lesson maps Python fundamentals to JS concepts you use daily.
"""

# =============================================================================
# 1. VARIABLES & DATA TYPES
# =============================================================================
# Python has no `let`, `const`, or `var`. Just assign directly.
# JS:  const name = "Alice";    Python:  name = "Alice"
# JS:  let age = 30;            Python:  age = 30

name = "Alice"          # str   (like JS string)
age = 30                # int   (like JS number, but no floats mixed in)
price = 19.99           # float (JS just has 'number' for both)
is_active = True        # bool  (note: True/False are capitalized, not true/false)
nothing = None          # NoneType (like JS null; Python has no 'undefined')

# Type checking -- Python is dynamically typed like JS, but stricter
print(type(name))       # <class 'str'>
print(isinstance(age, int))  # True

# String formatting -- Python's template literals
# JS:  `Hello, ${name}! You are ${age}.`
# Python f-strings (the equivalent, and just as nice):
greeting = f"Hello, {name}! You are {age}."
print(greeting)

# Multi-line strings (like JS template literals for multi-line)
bio = """
Name: {name}
Age: {age}
""".format(name=name, age=age)

# Useful string methods (most have JS equivalents)
print("hello world".upper())          # "HELLO WORLD"  -- JS: .toUpperCase()
print("Hello World".lower())          # "hello world"  -- JS: .toLowerCase()
print("hello world".split(" "))       # ['hello', 'world'] -- JS: .split(" ")
print(" hello ".strip())              # "hello" -- JS: .trim()
print("hello world".replace("world", "python"))  # JS: .replace()


# =============================================================================
# 2. COLLECTIONS: LISTS, TUPLES, SETS, DICTS
# =============================================================================

# --- Lists (like JS Arrays) ---
fruits = ["apple", "banana", "cherry"]
fruits.append("date")          # JS: .push()
fruits.insert(1, "blueberry")  # JS: .splice(1, 0, "blueberry")
removed = fruits.pop()         # JS: .pop()
print(fruits[0])               # "apple" -- same indexing as JS
print(fruits[-1])              # last element -- JS needs arr[arr.length - 1]
print(fruits[1:3])             # slicing -- no direct JS equivalent, like .slice(1,3)
print(len(fruits))             # JS: .length (Python uses a function, not a property)

# --- Tuples (immutable lists -- no JS equivalent) ---
# Use when data shouldn't change (coordinates, RGB values, etc.)
coordinates = (10, 20)
r, g, b = (255, 128, 0)  # destructuring -- JS: const [r, g, b] = [255, 128, 0]

# --- Sets (like JS Set) ---
unique_nums = {1, 2, 3, 3, 3}  # {1, 2, 3} -- duplicates removed
unique_nums.add(4)               # JS: .add()
print(3 in unique_nums)          # True -- JS: .has(3)

# --- Dictionaries (like JS Objects / Map) ---
# JS:  const user = { name: "Alice", age: 30 };
user = {"name": "Alice", "age": 30, "role": "developer"}
print(user["name"])              # JS: user.name or user["name"]
print(user.get("email", "N/A")) # safe access with default -- no JS equivalent
user["email"] = "alice@dev.com"  # add/update -- same as JS
del user["role"]                 # JS: delete user.role

# Looping through dicts
for key, value in user.items():  # JS: Object.entries(user).forEach(([k,v]) => ...)
    print(f"{key}: {value}")


# =============================================================================
# 3. CONTROL FLOW
# =============================================================================

# If/elif/else -- note: no braces, indentation matters!
# JS:  if (age >= 18) { ... } else if (age >= 13) { ... } else { ... }
score = 85
if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
else:
    grade = "F"

# Ternary -- Python version
# JS:  const status = age >= 18 ? "adult" : "minor"
status = "adult" if age >= 18 else "minor"

# Logical operators: and, or, not (instead of JS &&, ||, !)
if age >= 18 and is_active:
    print("Active adult user")


# =============================================================================
# 4. LOOPS
# =============================================================================

# For loop -- Python's for is like JS for...of
# JS:  for (const fruit of fruits) { console.log(fruit); }
for fruit in fruits:
    print(fruit)

# range() -- like a number generator
# JS:  for (let i = 0; i < 5; i++) { ... }
for i in range(5):       # 0, 1, 2, 3, 4
    print(i)

for i in range(2, 10, 2):  # 2, 4, 6, 8 (start, stop, step)
    print(i)

# enumerate -- get index + value (no need for manual counter)
# JS:  fruits.forEach((fruit, index) => ...)
for index, fruit in enumerate(fruits):
    print(f"{index}: {fruit}")

# While loop -- same concept as JS
count = 0
while count < 5:
    print(count)
    count += 1   # Note: Python has NO ++ or -- operators


# =============================================================================
# 5. FUNCTIONS
# =============================================================================

# Basic function
# JS:  function greet(name) { return `Hello, ${name}!`; }
def greet(name):
    """Docstring: describes what the function does (like JSDoc)."""
    return f"Hello, {name}!"

# Default parameters -- same concept as JS
def create_user(name, role="viewer", active=True):
    return {"name": name, "role": role, "active": active}

print(create_user("Bob"))
print(create_user("Carol", role="admin"))  # keyword arguments -- cleaner than JS

# *args and **kwargs -- like JS rest/spread
# JS:  function sum(...numbers) { ... }
def sum_all(*args):
    """*args collects positional args into a tuple."""
    return sum(args)

print(sum_all(1, 2, 3, 4))  # 10

def build_profile(**kwargs):
    """**kwargs collects keyword args into a dict (like JS object destructuring)."""
    return kwargs

print(build_profile(name="Alice", age=30, city="NYC"))

# Lambda -- like JS arrow functions (but single expression only)
# JS:  const double = (x) => x * 2;
double = lambda x: x * 2
print(double(5))  # 10

# Higher-order functions -- map, filter (like JS)
numbers = [1, 2, 3, 4, 5]
doubled = list(map(lambda x: x * 2, numbers))        # JS: .map(x => x * 2)
evens = list(filter(lambda x: x % 2 == 0, numbers))  # JS: .filter(x => x % 2 === 0)


# =============================================================================
# 6. LIST COMPREHENSIONS (Python superpower -- no JS equivalent)
# =============================================================================

# These replace map/filter with cleaner syntax
squared = [x ** 2 for x in range(10)]          # [0, 1, 4, 9, 16, ...]
evens = [x for x in range(20) if x % 2 == 0]  # filter
upper_fruits = [f.upper() for f in fruits]     # map

# Dict comprehension
word_lengths = {word: len(word) for word in ["hello", "world", "python"]}
# {'hello': 5, 'world': 5, 'python': 6}

# Nested comprehension (like nested loops)
matrix = [[i * j for j in range(1, 4)] for i in range(1, 4)]
# [[1, 2, 3], [2, 4, 6], [3, 6, 9]]


# =============================================================================
# 7. ERROR HANDLING
# =============================================================================

# JS:  try { ... } catch (error) { ... } finally { ... }
# Python: try/except/else/finally
try:
    result = 10 / 0
except ZeroDivisionError as e:
    print(f"Math error: {e}")
except (TypeError, ValueError) as e:
    print(f"Type or value error: {e}")
except Exception as e:
    # Catch-all (like JS catch without specific error type)
    print(f"Something went wrong: {e}")
else:
    # Runs only if NO exception occurred (no JS equivalent)
    print(f"Result: {result}")
finally:
    print("This always runs")

# Raising exceptions (like JS: throw new Error("..."))
def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


# =============================================================================
# 8. FILE I/O
# =============================================================================
import json
import os

# Writing a text file
# JS equivalent: fs.writeFileSync("output.txt", "Hello\nWorld")
with open("demo_output.txt", "w") as f:
    f.write("Hello\n")
    f.write("World\n")

# Reading a text file
# JS equivalent: const data = fs.readFileSync("output.txt", "utf-8")
with open("demo_output.txt", "r") as f:
    content = f.read()
    print(content)

# Reading line by line (memory efficient for large files)
with open("demo_output.txt", "r") as f:
    for line in f:
        print(line.strip())

# Working with JSON (you do this daily in MERN!)
# JS:  JSON.stringify(obj)  /  JSON.parse(str)
data = {"users": [{"name": "Alice"}, {"name": "Bob"}]}

# Write JSON
with open("demo_data.json", "w") as f:
    json.dump(data, f, indent=2)  # like JSON.stringify(data, null, 2)

# Read JSON
with open("demo_data.json", "r") as f:
    loaded = json.load(f)  # like JSON.parse()
    print(loaded["users"][0]["name"])  # "Alice"

# Cleanup demo files
for fname in ["demo_output.txt", "demo_data.json"]:
    if os.path.exists(fname):
        os.remove(fname)


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)

    # Exercise 1: Write a function that takes a list of dicts (like MongoDB docs)
    # and returns only those where "status" == "active"
    users_db = [
        {"name": "Alice", "status": "active", "age": 30},
        {"name": "Bob", "status": "inactive", "age": 25},
        {"name": "Carol", "status": "active", "age": 35},
    ]
    # Your solution:
    active_users = [u for u in users_db if u["status"] == "active"]
    print(f"Ex 1 - Active users: {active_users}")

    # Exercise 2: Write a function that reads a JSON file and returns
    # the data, or returns a default dict if the file doesn't exist
    def safe_read_json(filepath, default=None):
        try:
            with open(filepath, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default or {}

    print(f"Ex 2 - Safe read: {safe_read_json('nonexistent.json', {'empty': True})}")

    # Exercise 3: Transform a list of user dicts into a dict keyed by name
    # JS equivalent: users.reduce((acc, u) => ({...acc, [u.name]: u}), {})
    users_by_name = {u["name"]: u for u in users_db}
    print(f"Ex 3 - Users by name: {users_by_name}")

    # Exercise 4: FizzBuzz with list comprehension
    fizzbuzz = [
        "FizzBuzz" if i % 15 == 0
        else "Fizz" if i % 3 == 0
        else "Buzz" if i % 5 == 0
        else str(i)
        for i in range(1, 21)
    ]
    print(f"Ex 4 - FizzBuzz: {fizzbuzz}")

    print("\nAll exercises complete! Modify and re-run to experiment.")
