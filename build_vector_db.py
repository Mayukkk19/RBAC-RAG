import json
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np

# Step 1: Load chunked documents
with open("document_chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

# Step 2: Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Step 3: Create embeddings
texts = [chunk["text"] for chunk in chunks]
embeddings = model.encode(texts, convert_to_numpy=True)

# Step 4: Build FAISS index
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)

# Step 5: Save index
faiss.write_index(index, "faiss_index.bin")

# Step 6: Save metadata
with open("vector_metadata.json", "w", encoding="utf-8") as f:
    json.dump(chunks, f, indent=4)

print("Vector DB created successfully!")
print("Embeddings:", embeddings.shape)
