import re
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from rag.ingestion_pipeline import collection


model = SentenceTransformer("all-MiniLM-L6-v2")

def extract_filters(query):

    filters = {}
    query = query.lower()
    # Marks greater than
    marks_match = re.search(r"marks (greater than|above) (\d+)", query.lower())
    if marks_match:
        filters["marks"] = {"$gt": int(marks_match.group(2))}

    # City
    if "delhi" in query.lower():
        filters["city"] = "Delhi"

    # Subject
    if "mathematics" in query.lower() or "math" in query.lower():
        filters["subject"] = "Mathematics"

    return filters

def vector_search(query_embedding, top_k, filters):

    vector_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=filters if filters else None
    )
    vector_docs = vector_results["documents"][0]
    return vector_docs if vector_results["documents"] else []

def keyword_search(filters, query, top_k):
    data = collection.get()
    documents = data["documents"]
    metadatas = data["metadatas"]

    filtered_docs = []
    
    for doc, meta in zip(documents, metadatas):
        valid = True
        if "city" in filters and meta.get("city") != filters["city"]:
            valid = False
        if "marks" in filters:
            if meta["marks"] <= filters["marks"]["$gt"]:
                valid = False
        if valid:
            filtered_docs.append(doc)
    
    if not filtered_docs:
        return []

    tokenized_docs = [doc.split() for doc in filtered_docs]
    bm25 = BM25Okapi(tokenized_docs)
    bm25_scores = bm25.get_scores(query.split())

    # Rank keyword results
    keyword_results = sorted(
        zip(filtered_docs, bm25_scores),
        key=lambda x: x[1],
        reverse=True)[:top_k]

    keyword_docs = [doc for doc, score in keyword_results]
    return keyword_docs


def hybrid_search(filters, query, top_k=3):
    query_embedding = model.encode(query).tolist()
    vector_docs = vector_search(query_embedding, top_k, filters)
    print(f"result from vector search: {vector_docs}")
    keyword_docs = keyword_search(filters, query, top_k)
    print(f"result from keyword search: {keyword_docs}")
    # ---------- Combine Results ----------
    combined = list(set(vector_docs + keyword_docs))
    return combined[:top_k]