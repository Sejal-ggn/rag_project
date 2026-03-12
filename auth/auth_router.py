from fastapi import APIRouter
from passlib.context import CryptContext
from auth.jwt_handler import create_token
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["Authentication"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
fake_users = {}

class UserSignup(BaseModel):
    username: str
    password: str

@router.post("/signup")
def signup(user: UserSignup): # 2. Use the model here
    # 3. Access data via user.username and user.password
    hashed = pwd_context.hash(user.password)
    fake_users[user.username] = hashed
    return {"message": "User created"}


@router.post("/login")
def login(username: str, password: str):
    if username not in fake_users:
        return {"error": "User not found"}
    if not pwd_context.verify(password, fake_users[username]):
        return {"error": "Wrong password"}
    token = create_token({"username": username})
    return {"access_token": token}