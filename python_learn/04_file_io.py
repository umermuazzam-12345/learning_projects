# ============================================
# FILE I/O - A Guide for JS Developers
# ============================================

# Run this file: python 04_file_io.py
# In JS you use: fs.readFile, fs.writeFile
# In Python: built-in open() — no import needed!


# ---- 1. WRITING FILES ----

# 'w' = write mode (creates file or overwrites)
# 'with' auto-closes file (like try-with-resources — no need for .close())
with open("sample.txt", "w") as f:
    f.write("Hello, Python!\n")
    f.write("This is line 2\n")
    f.write("This is line 3\n")

print("✔ File written!")

# Write multiple lines at once
lines = ["Line A\n", "Line B\n", "Line C\n"]
with open("sample2.txt", "w") as f:
    f.writelines(lines)  # Like fs.writeFileSync(path, lines.join(''))


# ---- 2. READING FILES ----

# Read entire file (like fs.readFileSync)
with open("sample.txt", "r") as f:
    content = f.read()
    print(content)

# Read line by line (memory efficient for large files)
with open("sample.txt", "r") as f:
    for line in f:
        print(line.strip())  # .strip() removes \n (like .trim())

# Read all lines into a list
with open("sample.txt", "r") as f:
    lines = f.readlines()  # Returns ['Hello, Python!\n', 'This is line 2\n', ...]
    print(lines)

# Read specific number of characters
with open("sample.txt", "r") as f:
    chunk = f.read(5)  # Read first 5 characters
    print(chunk)       # "Hello"


# ---- 3. APPENDING (add to end of file) ----
with open("sample.txt", "a") as f:
    f.write("This line was appended!\n")

# Verify
with open("sample.txt", "r") as f:
    print(f.read())


# ---- 4. FILE MODES CHEAT SHEET ----
# "r"  — Read only (default). Error if file doesn't exist
# "w"  — Write only. Creates new / overwrites existing
# "a"  — Append only. Creates new if doesn't exist
# "r+" — Read + Write. Error if file doesn't exist
# "w+" — Write + Read. Creates new / overwrites existing
# "rb" — Read binary (images, PDFs, etc.)
# "wb" — Write binary


# ---- 5. WORKING WITH JSON FILES ----
# Very common — like reading/writing config files in Node
import json

# Write JSON (like fs.writeFileSync(path, JSON.stringify(data)))
data = {
    "users": [
        {"name": "Alice", "age": 30, "skills": ["Python", "JS"]},
        {"name": "Bob", "age": 25, "skills": ["React", "Node"]}
    ],
    "total": 2
}

with open("data.json", "w") as f:
    json.dump(data, f, indent=2)  # dump to file (not dumps for string)

# Read JSON (like JSON.parse(fs.readFileSync(path)))
with open("data.json", "r") as f:
    loaded = json.load(f)  # load from file (not loads for string)

print(loaded["users"][0]["name"])  # "Alice"
print(json.dumps(loaded, indent=2))  # Pretty print


# ---- 6. CSV FILES ----
# Very common in Python/data science — no good JS equivalent
import csv

# Write CSV
with open("people.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Name", "Age", "City"])       # Header
    writer.writerow(["Alice", 30, "New York"])
    writer.writerow(["Bob", 25, "London"])
    writer.writerow(["Charlie", 35, "Tokyo"])

# Read CSV
with open("people.csv", "r") as f:
    reader = csv.reader(f)
    header = next(reader)  # Skip/get header row
    print(f"Columns: {header}")
    for row in reader:
        print(f"  {row[0]} is {row[1]} from {row[2]}")

# DictReader — read as list of dicts (like parsing CSV to JSON)
with open("people.csv", "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(f"  {row['Name']} — {row['City']}")


# ---- 7. PATHLIB — Modern File Operations ----
# Better than os.path — object-oriented approach
from pathlib import Path

# Create Path objects
current_dir = Path(".")
home = Path.home()

# Check files
file_path = Path("sample.txt")
print(f"Exists: {file_path.exists()}")
print(f"Is file: {file_path.is_file()}")
print(f"Extension: {file_path.suffix}")      # ".txt"
print(f"Filename: {file_path.stem}")          # "sample"
print(f"Full name: {file_path.name}")         # "sample.txt"

# Read/write with pathlib (shortest way!)
file_path.write_text("Quick write with pathlib!\n")
content = file_path.read_text()
print(content)

# List files (like fs.readdirSync with filter)
py_files = list(current_dir.glob("*.py"))
print(f"Python files: {py_files}")

# Create directories
Path("new_folder/sub_folder").mkdir(parents=True, exist_ok=True)

# Join paths (use / operator — very pythonic!)
config_path = Path.home() / ".config" / "myapp" / "settings.json"
print(f"Config would be at: {config_path}")


# ---- 8. ERROR HANDLING WITH FILES ----
# Always good practice — files might not exist

# Method 1: try/except
try:
    with open("nonexistent.txt", "r") as f:
        content = f.read()
except FileNotFoundError:
    print("File not found!")
except PermissionError:
    print("No permission to read file!")

# Method 2: check first (like fs.existsSync)
from pathlib import Path
if Path("sample.txt").exists():
    print("File exists, safe to read")


# ---- 9. WORKING WITH BINARY FILES ----
# For images, PDFs, etc. — like Buffer in Node.js

# Copy a file using binary mode
with open("source.png", "rb") as src:
    with open("copy.png", "wb") as dst:
        dst.write(src.read())

# Or use shutil for file operations (like fs-extra in Node)
import shutil
shutil.copy("source.txt", "backup.txt")       # Copy file
shutil.copytree("src_dir", "dst_dir")          # Copy directory
shutil.move("old_path.txt", "new_path.txt")    # Move/rename


# ---- CLEANUP: Remove files we created ----
import os
for f in ["sample.txt", "sample2.txt", "data.json", "people.csv"]:
    if os.path.exists(f):
        os.remove(f)
print("\n✔ Cleaned up temporary files!")

print("\n✅ You've covered File I/O!")
