# Student RAG System with FastAPI

A robust Retrieval-Augmented Generation (RAG) system built with FastAPI, utilizing ChromaDB for vector storage and Llama 3.2 (via Ollama) for intelligent question answering.

## 🚀 Features
- **JWT Authentication**: Secure endpoints for data ingestion and querying.
- **Multi-Format Ingestion**: Supports CSV, JSON, and TXT files.
- **Hybrid Retrieval**: Combines Semantic Vector Search with BM25 Keyword Search for high accuracy.
- **Metadata Filtering**: Automatically extracts filters (City, Subject, Marks) from natural language queries.
- **Local LLM**: Integrated with Ollama for data privacy and local processing.

## 🛠️ Architecture Overview
1. **Data Layer**: ChromaDB stores document embeddings along with student metadata.
2. **Search Layer**: A hybrid pipeline that balances deep semantic meaning (Vector) with exact keyword matching (BM25).
3. **LLM Layer**: Llama 3.2:1b processes retrieved context to provide concise, factual answers.



## 📋 Setup Instructions

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) installed and running.

### Installation
1. **Clone the repo**:
   ```bash
   git clone <your-repo-link>
   cd Legistify_assesment_Sejal_Bansal
