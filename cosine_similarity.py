
import numpy as np

A = np.array([1, 3])
B = np.array([2, 4])

# Step 1: Calculate dot product
dot_product = np.dot(A, B)

# Step 2: Calculate magnitude of A
magnitude_A = np.linalg.norm(A)

# Step 3: Calculate magnitude of B
magnitude_B = np.linalg.norm(B)

# Step 4: Calculate cosine similarity
similarity = dot_product / (magnitude_A * magnitude_B)

print("Dot Product:", dot_product)
print("Magnitude A:", magnitude_A)
print("Magnitude B:", magnitude_B)
print("Cosine Similarity:", similarity)
