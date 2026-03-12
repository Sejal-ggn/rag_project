from fastapi import APIRouter, UploadFile, File
import shutil
import os
from rag.ingestion_pipeline import load_dataset, create_chunks, generate_embeddings, store_to_vectordb

router = APIRouter()

@router.post("/upload-document")
def upload_document(file: UploadFile = File(...)):

    file_path = f"data/{file.filename}"
    os.makedirs("data", exist_ok=True)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    data = load_dataset(file_path)
    documents, metadatas = create_chunks(data)
    embeddings = generate_embeddings(documents)
    store_to_vectordb(documents, embeddings, metadatas)
    return {
        "status": "success",
        "message": f"File '{file.filename}' processed and stored in vector database.",
        "chunks_created": len(documents)
    }
