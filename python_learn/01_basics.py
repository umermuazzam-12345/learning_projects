# ============================================
# PYTHON BASICS - A Guide for JS Developers
# ============================================

# Run this file: python 01_basics.py

# ---- 1. VARIABLES (no let/const/var needed) ----
# name = "Pera"
# age = 25
# is_developer = True  # Note: True/False (capitalized), not true/false
# salary = 50000.50

# print(name, age, is_developer, salary)

# Check types (like typeof in JS)
# print(type(name))    # <class 'str'>
# print(type(age))     # <class 'int'>
# print(type(salary))  # <class 'float'>
# print(type(is_developer))  # <class 'bool'>


# ---- 2. STRINGS (very similar to JS template literals) ----
# first = "John"
# last = "Doe"

# # f-strings = JS template literals (`${var}`)
# greeting = f"Hello, {first} {last}!"
# print(greeting)

# # String methods (similar to JS)
# print(first.upper())        # "JOHN"
# print(first.lower())        # "john"
# print(greeting.split(" "))  # ['Hello,', 'John', 'Doe!']
# print(len(greeting))        # length (not .length like JS)
# print(first.replace("J", "D"))  # "Dohn"

# # Slicing (no JS equivalent — super useful!)
# text = "Hello World"
# print(text[0:5])    # "Hello"  (start:end)
# print(text[6:])     # "World"  (from index 6 to end)
# print(text[:5])     # "Hello"  (from start to index 5)
# print(text[-5:])    # "World"  (last 5 chars)


# ---- 3. NUMBERS & MATH ----
# x = 10
# y = 3

# print(x + y)    # 13
# print(x - y)    # 7
# print(x * y)    # 30
# print(x / y)    # 3.333... (always float, like JS)
# print(x // y)   # 3  (floor division — no JS equivalent operator)
# print(x % y)    # 1  (modulo, same as JS)
# print(x ** y)   # 1000 (power — in JS: Math.pow(x, y) or x**y)

# # No Math object — use built-in functions or import math
# import math
# print(math.sqrt(16))   # 4.0
# print(math.floor(3.7)) # 3
# print(abs(-5))          # 5 (built-in, no import needed)
# print(round(3.14159, 2))  # 3.14


# ---- 4. LISTS (= JS Arrays) ----
# fruits = ["apple", "banana", "cherry"]

# print(fruits[0])      # "apple"
# print(fruits[-1])     # "cherry" (last item — no need for arr[arr.length-1])

# # Common methods (JS equivalent in comments)
# fruits.append("mango")     # .push()
# fruits.insert(1, "grape")  # .splice(1, 0, "grape")
# fruits.remove("banana")    # no direct JS equivalent
# popped = fruits.pop()      # .pop()
# print(fruits)

# # Slicing works on lists too!
# numbers = [0, 1, 2, 3, 4, 5]
# print(numbers[1:4])   # [1, 2, 3]
# print(numbers[::2])   # [0, 2, 4] (every 2nd item)

# # List comprehension (Python superpower — no JS equivalent)
# # Like .map() and .filter() combined in one line
# squares = [x**2 for x in range(6)]
# print(squares)  # [0, 1, 4, 9, 16, 25]

# evens = [x for x in range(10) if x % 2 == 0]
# print(evens)  # [0, 2, 4, 6, 8]


# # ---- 5. TUPLES (immutable lists — no JS equivalent) ----
# coordinates = (10, 20)
# print(coordinates[0])  # 10
# coordinates[0] = 5   # ERROR! Tuples can't be changed

# Useful for returning multiple values from functions
# and as dictionary keys


# ---- 6. DICTIONARIES (= JS Objects) ----
# person = {
#     "name": "John",
#     "age": 30,
#     "skills": ["Python", "JavaScript"]
# }

# print(person["name"])           # "John" (like obj["key"])
# print(person.get("email", "N/A"))  # "N/A" (safe access with default)

# person["email"] = "john@example.com"  # Add new key
# del person["age"]                      # Delete key (like delete obj.key)

# # Loop through dict
# for key, value in person.items():
#     print(f"{key}: {value}")

# # Dict comprehension
# squared_dict = {x: x**2 for x in range(5)}
# print(squared_dict)  # {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}


# # ---- 7. SETS (= JS Set) ----
# unique_nums = {1, 2, 3, 3, 4}
# print(unique_nums)  # {1, 2, 3, 4} (duplicates removed)

# unique_nums.add(5)
# unique_nums.discard(1)

# set_a = {1, 2, 3}
# set_b = {3, 4, 5}
# print(set_a | set_b)  # Union: {1, 2, 3, 4, 5}
# print(set_a & set_b)  # Intersection: {3}


# ---- 8. CONDITIONALS (no braces, just indentation!) ----
# age = 20

# if age >= 18:
#     print("Adult")
# elif age >= 13:
#     print("Teenager")
# else:
#     print("Child")

# # Ternary (like JS: condition ? a : b)
# status = "Adult" if age >= 18 else "Minor"
# print(status)

# # Python has no switch/case (until 3.10 added match)
# # match-case (Python 3.10+) — like switch in JS
# command = "start"
# match command:
#     case "start":
#         print("Starting...")
#     case "stop":
#         print("Stopping...")
#     case _:
#         print("Unknown command")  # _ is the default case


# ---- 9. LOOPS ----
# For loop (like for...of in JS)
# colors = ["red", "green", "blue"]

# for color in colors:
#     print(color)

# # range() = classic for(let i=0; i<5; i++)
# for i in range(5):
#     print(i)  # 0, 1, 2, 3, 4

# # enumerate() = .forEach((item, index))
# for index, color in enumerate(colors):
#     print(f"{index}: {color}")

# # While loop (same concept as JS)
# count = 0
# while count < 3:
#     print(count)
#     count += 1  # No count++ in Python!


# ---- 10. FUNCTIONS ----
# def instead of function
# def greet(name, greeting="Hello"):  # Default params work the same
#     return f"{greeting}, {name}!"

# print(greet("Pera"))
# print(greet("Pera", "Hey"))

# # *args = rest params (...args in JS)
# def add_all(*numbers):
#     return sum(numbers)

# print(add_all(1, 2, 3, 4))  # 10

# # **kwargs = named rest params (like destructured options object in JS)
# def create_user(**kwargs):
#     for key, value in kwargs.items():
#         print(f"{key}: {value}")

# create_user(name="John", age=30, role="dev")

# # Lambda = Arrow functions (but single expression only)
# double = lambda x: x * 2
# print(double(5))  # 10

# # map, filter (like JS but return iterators)
# nums = [1, 2, 3, 4, 5]
# doubled = list(map(lambda x: x * 2, nums))
# evens = list(filter(lambda x: x % 2 == 0, nums))
# print(doubled)  # [2, 4, 6, 8, 10]
# print(evens)    # [2, 4]


# ---- 11. NONE (= null in JS) ----
# result = None  # Not null, not undefined — just None

# if result is None:     # Use 'is', not '=='
#     print("No result")

# Python has no undefined — if a variable doesn't exist, it's an error


# ---- 12. TYPE CONVERSION ----
# Like JS but explicit — Python won't auto-convert
# num_str = "42"
# num = int(num_str)      # parseInt()
# flt = float(num_str)    # parseFloat()
# back_to_str = str(num)  # String()

# print(num + 8)  # 50 (in JS, "42" + 8 = "428" — Python would error!)


# ---- 13. INPUT (like prompt() in browser JS) ----
# Uncomment to try:
# user_input = input("What's your name? ")
# print(f"Hello, {user_input}!")


# ---- 14. ERROR HANDLING (try/except = try/catch) ----
# try:
#     result = 10 / 0
# except ZeroDivisionError as e:  # catch(e)
#     print(f"Error: {e}")
# except Exception as e:          # catch-all
#     print(f"Something went wrong: {e}")
# finally:
#     print("This always runs")   # same as JS finally


# ---- 15. USEFUL BUILT-IN FUNCTIONS ----
# nums = [3, 1, 4, 1, 5, 9]

# print(len(nums))       # 6 — length of any collection
# print(sorted(nums))    # [1, 1, 3, 4, 5, 9] — returns new sorted list
# print(min(nums))       # 1
# print(max(nums))       # 9
# print(sum(nums))       # 23
# print(any([False, True, False]))  # True — like .some() in JS
# print(all([True, True, False]))   # False — like .every() in JS

# zip — combine two lists (no JS equivalent)
# names = ["Alice", "Bob"]
# scores = [90, 85]
# paired = list(zip(names, scores))
# print(paired)  # [('Alice', 90), ('Bob', 85)]


# print("\n✅ You've covered the Python basics! Next up: OOP & modules")
