import pandas as pd
import os
import json
import uuid
from sentence_transformers import SentenceTransformer
import chromadb
import re


model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="./vector_db")
collection = client.get_or_create_collection(name="student_collection")

def load_dataset(file_path):
    extension = os.path.splitext(file_path)[1]
    # For CSV type of data
    if extension == ".csv":
        df = pd.read_csv(file_path)
        return df

    # For JSON type of data
    elif extension == ".json":
        with open(file_path, "r") as f:
            data = json.load(f)
        df = pd.DataFrame(data)
        return df

    # For TEXT data
    elif extension == ".txt":
        with open(file_path, "r") as f:
            text = f.read()
        return text

    else:
        raise ValueError("Unsupported file format")

#Function for chunking
def create_chunks(data):
    documents = []
    metadatas = []

    if isinstance(data, pd.DataFrame):
        for _, row in data.iterrows():
            # Formatting as a string helps the LLM understand the relationship between fields
            text = (f"Student Name: {row.get('student_name', 'N/A')}, "
                    f"Marks: {row.get('marks', 'N/A')}, Subject: {row.get('subject', 'N/A')}, "
                    f"Grade: {row.get('grade', 'N/A')}, School: {row.get('school', 'N/A')}")

            # Ensure metadata types are compatible (Chroma likes str, int, float, bool)
            metadata = {
                "student_name": str(row.get("student_name", "Unknown")),
                "subject": str(row.get("subject", "N/A")),
                "year": int(row["year"]) if "year" in row and pd.notna(row["year"]) else 0
            }

            documents.append(text)
            metadatas.append(metadata)
    else:
        # Basic character-based chunking for text files
        chunk_size = 300
        for i in range(0, len(data), chunk_size):
            documents.append(data[i : i + chunk_size])
            metadatas.append({"source": "text_file"})
            
    return documents, metadatas

def generate_embeddings(documents):
    embeddings = model.encode(documents)
    return embeddings.tolist()

def store_to_vectordb(documents, embeddings, metadatas):
    ids = [str(uuid.uuid4()) for _ in range(len(documents))]
    collection.add(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas
)

print("Data stored successfully")



