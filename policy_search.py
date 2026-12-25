import os
import json
import hashlib
import numpy as np
from sentence_transformers import SentenceTransformer

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

POLICY_FOLDER = "policy_docs"
CACHE_FILE = "embedding_cache.json"


def chunk_text(text, chunk_size=250):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks

def get_policy_chunks():
    all_chunks = []

    for filename in os.listdir(POLICY_FOLDER):
        if filename.endswith(".txt"):
            file_path = os.path.join(POLICY_FOLDER, filename)

            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()

            chunks = chunk_text(content)

            for chunk in chunks:
                all_chunks.append({
                    "text": chunk,
                    "source": filename
                })

    return all_chunks

def build_policy_index():
    all_chunks = get_policy_chunks()

    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            cache = json.load(file)
    else:
        cache = {}

    for item in all_chunks:
        chunk = item["text"]
        chunk_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()

        if chunk_hash not in cache:
            vector = model.encode(chunk).tolist()
            cache[chunk_hash] = vector

    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(cache, file)

    print("Policy index ready!")
    return all_chunks, cache

def search_policy_docs(query: str, top_k=3):
    all_chunks, cache = build_policy_index()

    query_vector = model.encode(query)
    results = []

    for item in all_chunks:
        chunk = item["text"]
        chunk_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()

        document_vector = np.array(cache[chunk_hash])
        query_array = np.array(query_vector)

        similarity = np.dot(query_array, document_vector) / (
            np.linalg.norm(query_array) * np.linalg.norm(document_vector)
        )

        results.append({
            "text": chunk,
            "source": item["source"],
            "score": float(similarity)
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:top_k]

if __name__ == "__main__":
    results = search_policy_docs("What are the rules for refunding damaged products?")

    print("\nPolicy Search Results:")
    for result in results:
        print("\nSource:", result["source"])
        print("Similarity:", round(result["score"], 3))
        print("Policy:", result["text"])