# ============================================
# PANDAS - Data Manipulation for AI/ML
# ============================================

# Install first: pip install pandas
# Run this file: python 08_pandas.py

# Pandas = Panel Data (like Excel/SQL but in Python)
# WHY for GenAI: Clean & prepare training data, analyze results,
# process CSVs, handle datasets for fine-tuning LLMs

import pandas as pd  # Always imported as 'pd'
import numpy as np


# ---- 1. SERIES (1D labeled array — like a named column) ----
s = pd.Series([10, 20, 30, 40], index=["a", "b", "c", "d"])
print(s)
print(s["b"])      # 20 — access by label
print(s[1])        # 20 — access by position
print(s.values)    # NumPy array underneath
print(s.mean())    # 25.0


# ---- 2. DATAFRAME (2D table — the star of Pandas) ----
# Think of it as a spreadsheet or SQL table

# Create from dictionary (like array of objects in JS)
data = {
    "name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
    "age": [28, 34, 45, 23, 31],
    "city": ["NYC", "London", "Tokyo", "NYC", "London"],
    "salary": [70000, 85000, 120000, 55000, 90000],
    "department": ["Engineering", "Marketing", "Engineering", "Marketing", "Engineering"]
}

df = pd.DataFrame(data)
print(df)
print()

# Basic info
print(f"Shape: {df.shape}")        # (5, 5) — 5 rows, 5 columns
print(f"Columns: {list(df.columns)}")
print(f"Data types:\n{df.dtypes}")


# ---- 3. VIEWING DATA ----
print("\n--- Viewing Data ---")
print(df.head(3))         # First 3 rows (default 5)
print(df.tail(2))         # Last 2 rows
print(df.describe())      # Stats summary (count, mean, std, min, max)
print(df.info())          # Column types, non-null counts


# ---- 4. SELECTING DATA ----
print("\n--- Selecting Data ---")

# Select column (like accessing object property)
print(df["name"])                    # Single column → Series
print(df[["name", "salary"]])       # Multiple columns → DataFrame

# Select rows by index
print(df.iloc[0])        # First row by position (like arr[0])
print(df.iloc[0:3])      # First 3 rows by position
print(df.iloc[0, 1])     # First row, second column → 28

# Select by label
print(df.loc[0, "name"])           # "Alice"
print(df.loc[0:2, ["name", "age"]])  # Rows 0-2, specific columns


# ---- 5. FILTERING (like .filter() in JS but way more powerful) ----
print("\n--- Filtering ---")

# Single condition
engineers = df[df["department"] == "Engineering"]
print(engineers)

# Multiple conditions (use & for AND, | for OR)
senior_engineers = df[(df["department"] == "Engineering") & (df["age"] > 30)]
print(senior_engineers)

high_earners = df[df["salary"] > 80000]
print(high_earners)

# isin() — like .includes() in JS
nyc_london = df[df["city"].isin(["NYC", "London"])]
print(nyc_london)

# String methods
df_name_a = df[df["name"].str.startswith("A")]
print(df_name_a)


# ---- 6. ADDING & MODIFYING COLUMNS ----
print("\n--- Modifying Data ---")

# Add new column (vectorized — no loop needed!)
df["bonus"] = df["salary"] * 0.1
print(df)

# Conditional column (like ternary but for entire column)
df["level"] = np.where(df["salary"] > 80000, "Senior", "Junior")
print(df[["name", "salary", "level"]])

# Apply custom function (like .map() in JS)
df["name_upper"] = df["name"].apply(lambda x: x.upper())
print(df[["name", "name_upper"]])

# Drop columns
df = df.drop(columns=["name_upper"])


# ---- 7. SORTING ----
print("\n--- Sorting ---")

print(df.sort_values("salary", ascending=False))  # Highest salary first
print(df.sort_values(["department", "salary"], ascending=[True, False]))


# ---- 8. GROUPBY (like SQL GROUP BY / Lodash _.groupBy) ----
print("\n--- GroupBy ---")

# Average salary by department
dept_avg = df.groupby("department")["salary"].mean()
print(dept_avg)

# Multiple aggregations
dept_stats = df.groupby("department").agg({
    "salary": ["mean", "min", "max"],
    "age": "mean",
    "name": "count"
})
print(dept_stats)

# Group by city, count people
city_counts = df.groupby("city")["name"].count()
print(city_counts)


# ---- 9. HANDLING MISSING DATA (crucial for real datasets) ----
print("\n--- Missing Data ---")

# Create data with missing values
df_missing = pd.DataFrame({
    "name": ["Alice", "Bob", None, "Diana"],
    "score": [85, None, 92, None],
    "grade": ["A", "B", "A", None]
})

print(df_missing)
print(f"\nMissing values:\n{df_missing.isnull().sum()}")

# Fill missing values
df_filled = df_missing.fillna({"name": "Unknown", "score": 0, "grade": "N/A"})
print(df_filled)

# Drop rows with missing values
df_clean = df_missing.dropna()
print(df_clean)

# Forward fill (useful for time series)
df_ffill = df_missing.fillna(method="ffill")
print(df_ffill)


# ---- 10. MERGING & JOINING (like SQL JOIN / spreading data) ----
print("\n--- Merging ---")

employees = pd.DataFrame({
    "emp_id": [1, 2, 3, 4],
    "name": ["Alice", "Bob", "Charlie", "Diana"],
    "dept_id": [101, 102, 101, 103]
})

departments = pd.DataFrame({
    "dept_id": [101, 102, 103],
    "dept_name": ["Engineering", "Marketing", "Sales"]
})

# Inner join (like SQL JOIN)
merged = pd.merge(employees, departments, on="dept_id")
print(merged)

# Left join (keep all employees)
merged_left = pd.merge(employees, departments, on="dept_id", how="left")
print(merged_left)

# Concat (like [...arr1, ...arr2] or UNION in SQL)
df1 = pd.DataFrame({"name": ["Alice"], "age": [28]})
df2 = pd.DataFrame({"name": ["Bob"], "age": [34]})
combined = pd.concat([df1, df2], ignore_index=True)
print(combined)


# ---- 11. READING & WRITING FILES ----
print("\n--- File I/O ---")

# CSV (most common)
df.to_csv("employees.csv", index=False)      # Write
df_read = pd.read_csv("employees.csv")       # Read
print(df_read.head())

# JSON
df.to_json("employees.json", orient="records", indent=2)
df_json = pd.read_json("employees.json")

# Excel (needs: pip install openpyxl)
# df.to_excel("employees.xlsx", index=False)
# df_excel = pd.read_excel("employees.xlsx")

# From dict/list (like converting API response)
api_response = [
    {"id": 1, "text": "Hello", "tokens": 5},
    {"id": 2, "text": "World", "tokens": 3}
]
df_api = pd.DataFrame(api_response)
print(df_api)


# ---- 12. PRACTICAL: PREPARING TEXT DATA FOR LLM ----
print("\n--- Practical: LLM Data Prep ---")

# Simulating a dataset of documents for RAG/fine-tuning
documents = pd.DataFrame({
    "doc_id": range(1, 7),
    "text": [
        "Python is a programming language",
        "Machine learning uses algorithms",
        "Deep learning is a subset of ML",
        "",  # Empty
        "Natural language processing handles text",
        "LLMs are large language models"
    ],
    "category": ["programming", "ml", "ml", "misc", "nlp", "nlp"],
    "word_count": [5, 4, 7, 0, 5, 5]
})

# Clean the data
print("Before cleaning:")
print(documents)

# Remove empty documents
documents = documents[documents["text"].str.len() > 0]

# Filter by category
ml_docs = documents[documents["category"].isin(["ml", "nlp"])]
print(f"\nML/NLP documents:\n{ml_docs}")

# Add text length for chunking decisions
documents["char_count"] = documents["text"].str.len()
print(f"\nWith char counts:\n{documents}")

# Stats
print(f"\nCategory distribution:\n{documents['category'].value_counts()}")
print(f"Avg word count: {documents['word_count'].mean():.1f}")


# Cleanup
import os
for f in ["employees.csv", "employees.json"]:
    if os.path.exists(f):
        os.remove(f)


print("\n✅ You've covered Pandas! Ready for GenAI libraries.")
