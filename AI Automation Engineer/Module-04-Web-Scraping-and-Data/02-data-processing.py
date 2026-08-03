"""
Module 04 - Lesson 02: Data Processing with pandas & matplotlib
================================================================
For MERN developers: pandas is like Lodash on steroids for tabular data.
DataFrames are basically spreadsheets you can code against.

JS comparison: .filter() -> df[condition], .map() -> df.apply(),
.reduce() -> df.agg(), .sort() -> df.sort_values()

Prerequisites: pip install pandas matplotlib openpyxl
"""

import pandas as pd
import matplotlib.pyplot as plt
import json

# =============================================================================
# 1. CREATING DATAFRAMES - Like arrays of objects, but way more powerful
# =============================================================================

def dataframe_basics():
    """DataFrames = structured tables. Think MongoDB collections with columns."""

    # From a list of dicts - exactly like your Express API responses
    users = [
        {"name": "Alice", "role": "backend", "salary": 120000, "years": 5},
        {"name": "Bob", "role": "frontend", "salary": 95000, "years": 3},
        {"name": "Carol", "role": "fullstack", "salary": 110000, "years": 4},
        {"name": "Dave", "role": "frontend", "salary": 88000, "years": 2},
        {"name": "Eve", "role": "backend", "salary": 130000, "years": 7},
        {"name": "Frank", "role": "fullstack", "salary": 105000, "years": 3},
    ]
    df = pd.DataFrame(users)
    print("DataFrame from dicts:")
    print(df)
    print(f"\nShape: {df.shape}")       # (6, 4) = rows, cols
    print(f"Columns: {list(df.columns)}")
    print(f"Types:\n{df.dtypes}")

    # Quick stats - no JS equivalent, you'd need multiple .reduce() calls
    print(f"\nSummary stats:\n{df.describe()}")

    return df


# =============================================================================
# 2. READING DATA - CSV, JSON, Excel
# =============================================================================

def reading_data_demo():
    """Read from various file formats. Way easier than fs.readFile + parsing."""

    # First create sample files to read
    sample_data = pd.DataFrame({
        "product": ["Widget A", "Widget B", "Widget C", "Widget D"],
        "price": [29.99, 19.99, 39.99, 24.99],
        "category": ["electronics", "home", "electronics", "home"],
        "stock": [150, 0, 75, 200],
    })

    # Save to different formats
    sample_data.to_csv("products.csv", index=False)
    sample_data.to_json("products.json", orient="records", indent=2)
    sample_data.to_excel("products.xlsx", index=False)

    # Read them back
    df_csv = pd.read_csv("products.csv")
    df_json = pd.read_json("products.json")
    df_excel = pd.read_excel("products.xlsx")

    print("From CSV:")
    print(df_csv.head(2))  # .head(n) = .slice(0, n)

    # Read from URL directly - like fetch() but returns a DataFrame
    # df_web = pd.read_csv("https://example.com/data.csv")

    # Read with options
    # df = pd.read_csv("big_file.csv", nrows=1000, usecols=["name", "price"])

    return df_csv


# =============================================================================
# 3. FILTERING - Like .filter() but with boolean indexing
# =============================================================================

def filtering_demo(df: pd.DataFrame):
    """
    JS:  users.filter(u => u.salary > 100000)
    Py:  df[df['salary'] > 100000]
    """
    print("\n--- FILTERING ---")

    # Single condition
    high_earners = df[df["salary"] > 100000]
    print(f"Salary > 100k:\n{high_earners}\n")

    # Multiple conditions (use & for AND, | for OR, ~ for NOT)
    # JS: users.filter(u => u.role === 'backend' && u.years > 4)
    senior_backend = df[(df["role"] == "backend") & (df["years"] > 4)]
    print(f"Senior backend devs:\n{senior_backend}\n")

    # .isin() - like .includes()
    # JS: users.filter(u => ['frontend', 'fullstack'].includes(u.role))
    ui_devs = df[df["role"].isin(["frontend", "fullstack"])]
    print(f"UI-capable devs:\n{ui_devs}\n")

    # String methods - .str accessor
    # JS: users.filter(u => u.name.startsWith('A'))
    a_names = df[df["name"].str.startswith("A")]
    print(f"Names starting with A:\n{a_names}\n")

    # Query method - SQL-like syntax (often cleaner)
    result = df.query("salary > 100000 and years >= 4")
    print(f"Query syntax:\n{result}")


# =============================================================================
# 4. TRANSFORMING - Like .map() and computed properties
# =============================================================================

def transforming_demo(df: pd.DataFrame):
    """
    JS: users.map(u => ({...u, salaryK: u.salary / 1000}))
    Py: df['salary_k'] = df['salary'] / 1000
    """
    print("\n--- TRANSFORMING ---")
    df = df.copy()  # Don't mutate original (like spreading in JS)

    # Add computed columns
    df["salary_k"] = df["salary"] / 1000
    df["experience_level"] = df["years"].apply(
        lambda y: "senior" if y >= 5 else "mid" if y >= 3 else "junior"
    )

    print(f"With computed columns:\n{df}\n")

    # Rename columns - like destructuring with aliases
    df_renamed = df.rename(columns={"name": "full_name", "years": "yoe"})
    print(f"Renamed:\n{df_renamed.head(2)}\n")

    # Apply a function to a column - like .map()
    df["name_upper"] = df["name"].str.upper()

    # Apply a function row-wise - like .map() on objects
    df["summary"] = df.apply(
        lambda row: f"{row['name']} ({row['role']}, {row['years']}yr)", axis=1
    )
    print(f"With summary:\n{df[['summary', 'salary_k']].head(3)}")

    return df


# =============================================================================
# 5. GROUPING & AGGREGATION - Like .reduce() but grouped
# =============================================================================

def grouping_demo(df: pd.DataFrame):
    """
    JS equivalent would be something like:
      Object.groupBy(users, u => u.role)  // then reduce each group
    pandas does this in one line.
    """
    print("\n--- GROUPING & AGGREGATION ---")

    # Group by role, get average salary
    by_role = df.groupby("role")["salary"].mean()
    print(f"Avg salary by role:\n{by_role}\n")

    # Multiple aggregations at once
    role_stats = df.groupby("role").agg(
        count=("name", "count"),
        avg_salary=("salary", "mean"),
        max_salary=("salary", "max"),
        avg_years=("years", "mean"),
    ).round(0)
    print(f"Role stats:\n{role_stats}\n")

    # Value counts - like a frequency counter
    # JS: roles.reduce((acc, r) => ({...acc, [r]: (acc[r]||0)+1}), {})
    print(f"Role distribution:\n{df['role'].value_counts()}\n")

    # Pivot table - spreadsheet-style summary
    # (No simple JS equivalent, you'd write 20+ lines)
    print(f"Pivot:\n{df.pivot_table(values='salary', index='role', aggfunc=['mean', 'count'])}")


# =============================================================================
# 6. DATA CLEANING - The boring but critical part
# =============================================================================

def cleaning_demo():
    """Real data is messy. pandas makes cleanup manageable."""
    print("\n--- DATA CLEANING ---")

    dirty_data = pd.DataFrame({
        "name": ["Alice", "Bob", None, "Dave", "Eve", "Bob"],
        "email": ["alice@co.com", "BOB@CO.COM", "carol@co.com", None, "eve@co.com", "bob@co.com"],
        "salary": [120000, 95000, 110000, 88000, None, 95000],
        "start_date": ["2020-01-15", "2021-03-bad", "2019-06-01", "2022-01-01", "2018-05-15", "2021-03-20"],
    })
    print(f"Dirty data:\n{dirty_data}\n")

    # Check for nulls
    print(f"Null counts:\n{dirty_data.isnull().sum()}\n")

    # Drop rows with any nulls
    clean1 = dirty_data.dropna()
    print(f"After dropna: {len(clean1)} rows (from {len(dirty_data)})")

    # Fill nulls instead
    clean2 = dirty_data.copy()
    clean2["salary"] = clean2["salary"].fillna(clean2["salary"].median())
    clean2["name"] = clean2["name"].fillna("Unknown")
    print(f"After fillna:\n{clean2}\n")

    # Remove duplicates
    # JS: [...new Map(users.map(u => [u.email.toLowerCase(), u])).values()]
    clean2["email"] = clean2["email"].str.lower()
    clean2 = clean2.drop_duplicates(subset=["email"], keep="first")
    print(f"After dedup: {len(clean2)} rows")

    # Parse dates safely
    clean2["start_date"] = pd.to_datetime(clean2["start_date"], errors="coerce")
    print(f"\nDate column:\n{clean2[['name', 'start_date']]}")
    print(f"Bad dates become NaT (Not a Time): {clean2['start_date'].isna().sum()} invalid")


# =============================================================================
# 7. MERGING / JOINING - Like SQL JOINs or MongoDB $lookup
# =============================================================================

def merging_demo():
    """
    You know JOINs from SQL or $lookup from MongoDB aggregation.
    pandas merge() works the same way.
    """
    print("\n--- MERGING ---")

    employees = pd.DataFrame({
        "emp_id": [1, 2, 3, 4],
        "name": ["Alice", "Bob", "Carol", "Dave"],
        "dept_id": [10, 20, 10, 30],
    })

    departments = pd.DataFrame({
        "dept_id": [10, 20, 40],
        "dept_name": ["Engineering", "Design", "Marketing"],
    })

    # Inner join (default) - like INNER JOIN or $lookup with match
    inner = pd.merge(employees, departments, on="dept_id")
    print(f"Inner join:\n{inner}\n")

    # Left join - keep all employees even without matching dept
    left = pd.merge(employees, departments, on="dept_id", how="left")
    print(f"Left join:\n{left}\n")

    # Concatenate DataFrames - like [...arr1, ...arr2]
    batch1 = pd.DataFrame({"name": ["Alice"], "score": [95]})
    batch2 = pd.DataFrame({"name": ["Bob"], "score": [88]})
    combined = pd.concat([batch1, batch2], ignore_index=True)
    print(f"Concatenated:\n{combined}")


# =============================================================================
# 8. BASIC VISUALIZATION - matplotlib
# =============================================================================

def visualization_demo(df: pd.DataFrame):
    """Quick charts from DataFrames. Like Chart.js but from Python."""
    print("\n--- VISUALIZATION ---")

    # Bar chart - salary by person
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    # 1. Bar chart
    df.plot(kind="bar", x="name", y="salary", ax=axes[0, 0], color="steelblue", legend=False)
    axes[0, 0].set_title("Salary by Person")
    axes[0, 0].set_ylabel("Salary ($)")
    axes[0, 0].tick_params(axis="x", rotation=45)

    # 2. Grouped bar - salary by role
    df.groupby("role")["salary"].mean().plot(kind="bar", ax=axes[0, 1], color="coral")
    axes[0, 1].set_title("Avg Salary by Role")
    axes[0, 1].tick_params(axis="x", rotation=45)

    # 3. Scatter plot - years vs salary
    df.plot(kind="scatter", x="years", y="salary", ax=axes[1, 0], color="green", s=80)
    axes[1, 0].set_title("Experience vs Salary")

    # 4. Pie chart - role distribution
    df["role"].value_counts().plot(kind="pie", ax=axes[1, 1], autopct="%1.0f%%")
    axes[1, 1].set_title("Role Distribution")
    axes[1, 1].set_ylabel("")

    plt.tight_layout()
    plt.savefig("salary_analysis.png", dpi=150)
    print("Saved chart to salary_analysis.png")
    # plt.show()  # Uncomment to display interactively


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("DATA PROCESSING WITH PANDAS")
    print("=" * 60)

    df = dataframe_basics()

    print("\n--- Reading Data Demo ---")
    reading_data_demo()

    filtering_demo(df)
    df_transformed = transforming_demo(df)
    grouping_demo(df)
    cleaning_demo()
    merging_demo()

    print("\n--- Visualization ---")
    visualization_demo(df)

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Load the books.csv from Lesson 01. Clean prices (remove $),
       convert to float, find avg price by rating. Plot a bar chart.

    2. Create a DataFrame of your npm packages (name, version, downloads).
       Group by first letter, find which letter has most packages.

    3. Merge two CSVs: one with user profiles, one with user orders.
       Calculate total spend per user. (Like a MongoDB $lookup + $group)

    4. Read a JSON API response, normalize nested data with
       pd.json_normalize(), then filter and export to Excel.

    5. Build a data pipeline: scrape -> clean -> analyze -> visualize.
       Chain Lesson 01 scraping with Lesson 02 processing.
    """)
