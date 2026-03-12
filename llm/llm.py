from fastapi import APIRouter
from models.models import QuestionRequest
from rag.extraction_pipeline import extract_filters, hybrid_search
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:1b"
router = APIRouter()


PROMPT = """
You are an academic data assistant.
Use the provided context to answer the question.
If the answer is not present in the context, say:
"I could not find the answer in the provided dataset."

Context:
{context}

Question:
{question}

Answer:
"""

def generate_answer(context, question):
    context_text = "\n\n".join(context) if isinstance(context, list) else context

    prompt = PROMPT.format(
        context=context_text,
        question=question
    )
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status() # Check for Ollama errors
        return response.json()["response"]
    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}"

@router.post("/ask-question")
def ask_question(request: QuestionRequest):
    query = request.question
    filters = extract_filters(query)
    print(f"filters in llm.py: {filters}")
    docs = hybrid_search(filters, query)
    print(f"docs in llm.py {docs}")
    llm_response = generate_answer(docs, query)
    print(llm_response)
    return {"question": query, "answer": llm_response}
    
if __name__ == "__main__":
    test_query = "How much did yashraj score?"
    ask_question(test_query)
