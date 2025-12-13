import os
import json
import re
import pandas as pd

DATA_FOLDER = "Fintech-data"
OUTPUT_JSON = "document_chunks.json"
CHUNK_WORDS = 350   # roughly 350 words per chunk

def read_markdown(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print("Failed read markdown:", path, e)
        return ""

def read_csv(path):
    try:
        df = pd.read_csv(path)
        # convert dataframe to a readable single string
        return df.to_string(index=False)
    except Exception as e:
        print("Failed read csv:", path, e)
        return ""

def clean_text(text):
    # collapse whitespace and remove weird control chars
    text = re.sub(r"\s+", " ", str(text))
    text = re.sub(r"[^\x00-\x7F]+", " ", text)  # remove non-ascii characters
    return text.strip()

def chunk_text(text, words_per_chunk=CHUNK_WORDS):
    words = text.split()
    chunks = []
    for i in range(0, len(words), words_per_chunk):
        chunk = " ".join(words[i:i+words_per_chunk])
        chunks.append(chunk)
    return chunks

def assign_roles(folder_name):
    folder = folder_name.lower()
    if folder == "finance":
        return ["Finance", "C-Level"]
    if folder == "marketing":
        return ["Marketing", "C-Level"]
    if folder == "hr":
        return ["HR", "C-Level"]
    if folder == "engineering":
        return ["Engineering", "C-Level"]
    if folder == "general":
        return ["Employee", "C-Level"]
    return ["C-Level"]

def process_all_documents(root_folder=DATA_FOLDER):
    chunks_out = []
    doc_counter = 0

    if not os.path.isdir(root_folder):
        print("ERROR: data folder not found:", root_folder)
        return

    for folder in sorted(os.listdir(root_folder)):
        folder_path = os.path.join(root_folder, folder)
        if not os.path.isdir(folder_path):
            continue

        for fname in sorted(os.listdir(folder_path)):
            path = os.path.join(folder_path, fname)
            lower = fname.lower()
            if lower.endswith(".md"):
                raw = read_markdown(path)
            elif lower.endswith(".csv"):
                raw = read_csv(path)
            elif lower.endswith(".txt"):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        raw = f.read()
                except:
                    raw = ""
            else:
                # skip other file types
                continue

            cleaned = clean_text(raw)
            if not cleaned:
                continue

            chunks = chunk_text(cleaned, CHUNK_WORDS)
            roles = assign_roles(folder)

            for idx, chunk in enumerate(chunks):
                chunks_out.append({
                    "doc_id": f"doc{doc_counter}",
                    "chunk_id": f"doc{doc_counter}_chunk{idx}",
                    "folder": folder,
                    "filename": fname,
                    "text": chunk,
                    "roles_allowed": roles
                })
            doc_counter += 1

    # save JSON
    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(chunks_out, out, indent=2, ensure_ascii=False)

    print(f"Processing complete. {len(chunks_out)} chunks written to {OUTPUT_JSON}")

if __name__ == "__main__":
    process_all_documents()
