# ============================================
# NUMPY - Foundation of ALL AI/ML in Python
# ============================================

# Install first: pip install numpy
# Run this file: python 07_numpy.py

# NumPy = Numerical Python
# WHY: Every AI library (PyTorch, TensorFlow, LangChain) uses NumPy arrays
# under the hood. Embeddings, vectors, matrices — all NumPy.

import numpy as np  # Always imported as 'np' — universal convention


# ---- 1. CREATING ARRAYS ----
# NumPy arrays = JS arrays but WAY faster & fixed-type

# From Python list
arr = np.array([1, 2, 3, 4, 5])
print(arr)          # [1 2 3 4 5]
print(type(arr))    # <class 'numpy.ndarray'>

# 2D array (matrix) — like array of arrays
matrix = np.array([
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
])
print(matrix)

# Common creation functions
print(np.zeros(5))           # [0. 0. 0. 0. 0.]
print(np.ones((2, 3)))       # 2x3 matrix of ones
print(np.full((2, 2), 7))   # 2x2 matrix filled with 7
print(np.arange(0, 10, 2))  # [0 2 4 6 8] — like range()
print(np.linspace(0, 1, 5)) # [0. 0.25 0.5 0.75 1.] — evenly spaced
print(np.eye(3))             # 3x3 identity matrix
print(np.random.rand(3))    # 3 random floats [0, 1)
print(np.random.randn(3))   # 3 random from normal distribution


# ---- 2. ARRAY PROPERTIES ----
arr = np.array([[1, 2, 3], [4, 5, 6]])

print(f"Shape: {arr.shape}")     # (2, 3) — 2 rows, 3 columns
print(f"Dimensions: {arr.ndim}") # 2
print(f"Size: {arr.size}")       # 6 (total elements)
print(f"Data type: {arr.dtype}") # int64
print(f"Item size: {arr.itemsize} bytes")  # 8


# ---- 3. INDEXING & SLICING (like JS but more powerful) ----
arr = np.array([10, 20, 30, 40, 50])

print(arr[0])      # 10
print(arr[-1])     # 50
print(arr[1:4])    # [20 30 40]
print(arr[::2])    # [10 30 50] — every 2nd element

# 2D indexing — [row, column]
matrix = np.array([
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
])

print(matrix[0, 0])    # 1 (first row, first col)
print(matrix[1, 2])    # 6 (second row, third col)
print(matrix[0])       # [1 2 3] (entire first row)
print(matrix[:, 1])    # [2 5 8] (entire second column)
print(matrix[0:2, 1:]) # [[2 3] [5 6]] (submatrix)

# Boolean indexing (filtering — like .filter() but faster)
arr = np.array([1, 2, 3, 4, 5, 6, 7, 8])
print(arr[arr > 4])         # [5 6 7 8]
print(arr[arr % 2 == 0])    # [2 4 6 8]

# Fancy indexing
print(arr[[0, 3, 5]])  # [1 4 6] — pick specific indices


# ---- 4. OPERATIONS (vectorized — no loops needed!) ----
# This is why NumPy is fast: operations on entire arrays at once

a = np.array([1, 2, 3, 4])
b = np.array([10, 20, 30, 40])

# Element-wise operations (no need for .map()!)
print(a + b)     # [11 22 33 44]
print(a * b)     # [10 40 90 160]
print(a ** 2)    # [1 4 9 16]
print(a + 10)    # [11 12 13 14] — broadcasting (scalar to array)
print(a > 2)     # [False False True True]

# Comparison: JS vs NumPy
# JS:  arr.map(x => x * 2)
# NumPy: arr * 2  — that's it! And 100x faster


# ---- 5. MATH FUNCTIONS ----
arr = np.array([1, 4, 9, 16, 25])

print(np.sqrt(arr))     # [1. 2. 3. 4. 5.]
print(np.sum(arr))      # 55
print(np.mean(arr))     # 11.0 (average)
print(np.median(arr))   # 9.0
print(np.std(arr))      # Standard deviation
print(np.min(arr))      # 1
print(np.max(arr))      # 25
print(np.argmax(arr))   # 4 (INDEX of max value)

# Matrix math
matrix = np.array([[1, 2], [3, 4]])
print(np.sum(matrix, axis=0))  # [4 6] — sum each column
print(np.sum(matrix, axis=1))  # [3 7] — sum each row


# ---- 6. RESHAPING ----
# Critical for AI — models expect specific shapes

arr = np.arange(12)  # [0, 1, 2, ..., 11]
print(arr.shape)     # (12,)

# Reshape to 3x4 matrix
reshaped = arr.reshape(3, 4)
print(reshaped)
# [[ 0  1  2  3]
#  [ 4  5  6  7]
#  [ 8  9 10 11]]

# Reshape to 2x2x3 (3D — like batches of data)
reshaped_3d = arr.reshape(2, 2, 3)
print(reshaped_3d.shape)  # (2, 2, 3)

# Flatten back to 1D
print(reshaped.flatten())  # [0 1 2 ... 11]

# Transpose (swap rows and columns)
print(reshaped.T)
print(reshaped.T.shape)  # (4, 3)

# -1 means "figure it out automatically"
print(arr.reshape(4, -1))   # (4, 3) — NumPy calculates 3
print(arr.reshape(-1, 6))   # (2, 6) — NumPy calculates 2


# ---- 7. STACKING & SPLITTING ----
a = np.array([1, 2, 3])
b = np.array([4, 5, 6])

# Stack (combine arrays)
print(np.hstack([a, b]))          # [1 2 3 4 5 6] — horizontal
print(np.vstack([a, b]))          # [[1 2 3] [4 5 6]] — vertical
print(np.column_stack([a, b]))    # [[1 4] [2 5] [3 6]]

# Split
arr = np.arange(12)
print(np.split(arr, 3))  # [array([0,1,2,3]), array([4,5,6,7]), array([8,9,10,11])]


# ---- 8. DOT PRODUCT & LINEAR ALGEBRA ----
# Essential for understanding embeddings & neural networks

a = np.array([1, 2, 3])
b = np.array([4, 5, 6])

# Dot product (similarity between vectors — used in embeddings!)
dot = np.dot(a, b)  # 1*4 + 2*5 + 3*6 = 32
print(f"Dot product: {dot}")

# Matrix multiplication
A = np.array([[1, 2], [3, 4]])
B = np.array([[5, 6], [7, 8]])
print(A @ B)  # @ operator = matrix multiply
# [[19 22]
#  [43 50]]


# ---- 9. PRACTICAL: COSINE SIMILARITY ----
# This is HOW vector search works in AI (RAG, embeddings, etc.)

def cosine_similarity(vec_a, vec_b):
    """Measures how similar two vectors are (1 = identical, 0 = unrelated)"""
    dot_product = np.dot(vec_a, vec_b)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    return dot_product / (norm_a * norm_b)

# Simulating word embeddings
cat = np.array([0.9, 0.1, 0.8, 0.2])    # "cat" embedding
kitten = np.array([0.85, 0.15, 0.75, 0.25])  # "kitten" embedding
car = np.array([0.1, 0.9, 0.2, 0.8])    # "car" embedding

print(f"\n--- Cosine Similarity (used in vector DBs) ---")
print(f"cat vs kitten: {cosine_similarity(cat, kitten):.4f}")  # ~0.99 (very similar)
print(f"cat vs car:    {cosine_similarity(cat, car):.4f}")      # ~0.36 (very different)


# ---- 10. BROADCASTING (automatic shape matching) ----
# NumPy automatically expands smaller arrays to match larger ones

matrix = np.array([[1, 2, 3], [4, 5, 6]])  # Shape: (2, 3)
row = np.array([10, 20, 30])                # Shape: (3,)

print(f"\n--- Broadcasting ---")
print(matrix + row)  # Row is added to EACH row of matrix
# [[11 22 33]
#  [14 25 36]]

# This is how batch normalization works in neural networks!


print("\n✅ You've covered NumPy! The foundation for all AI work.")
