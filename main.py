from fastapi import FastAPI, Body, Depends
from auth.auth_handler import sign_jwt, get_password_hash, verify_password
from auth.auth_bearer import JWTBearer
from rag.rag_pipeline import router as rag_router
from llm.llm import router as llm_router

app = FastAPI()
users = []

@app.post("/user/signup", tags=["user"])
async def create_user(user_data: dict = Body(...)):
    user_data["password"] = get_password_hash(user_data["password"])
    users.append(user_data) 
    return sign_jwt(user_data["email"])

@app.post("/user/login", tags=["user"])
async def user_login(user_data: dict = Body(...)):
    # Check if user exists and password matches
    for user in users:
        if user["email"] == user_data["email"] and verify_password(user_data["password"], user["password"]):
            return sign_jwt(user_data["email"])
    return {"error": "Wrong login details!"}

app.include_router(rag_router, tags=["RAG"], dependencies=[Depends(JWTBearer())])
app.include_router(llm_router, tags=["LLM"], dependencies=[Depends(JWTBearer())])


