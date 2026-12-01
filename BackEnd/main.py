import os
import shutil
from fastapi import (
FastAPI, Depends, HTTPException, UploadFile, File
)
from fastapi.security import (
OAuth2PasswordRequestForm
)
from pydantic import BaseModel, Field
from database import (
create_users_table, create_user
)
from auth import (
hash_password, authenticate_user,
create_access_token, get_current_user
)
from rag import (
create_vector_store, ask_question
)

app = FastAPI(
    title="Authenticated RAG API", 
    description="FastAPI + JWT + RAG", 
    version="1.0"
)

create_users_table()

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=6, max_length=100)

class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)

@app.get('/')
def home():
    return {"message": "Authenticated RAG API"}

@app.post('/register')
def Register(request:RegisterRequest):
    password_hash = hash_password(
        request.password
    )
    success = create_user(
        request.username,
        password_hash
    )
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )
    return {
        "message": "User registered successfully", 
        "username": request.username
    }

@app.post('/login')
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(
        form_data.username, 
        form_data.password
    )
    if not user:
        raise HTTPException(
            status_code=401, 
            detail="Incorrect username or password"
        )
    access_token = create_access_token(user["username"])
    return {
        "access_token": access_token, 
        "token_type": "bearer" 
    }

@app.get('/me')
def get_me(current_user = Depends(get_current_user)):
    return {
        "username": current_user["username"]
    }

@app.post('/upload')
async def upload_document(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, 
        detail="Only PDF files are allowed")
    os.makedirs(
        "uploads", 
        exist_ok=True
    )
    file_path = os.path.join(
        "uploads",
        file.filename
    )
    with open(file_path,'wb') as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )
    try:
        chunk_count = create_vector_store(file_path)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=str(e)
        )
    return {"message": "Document processed successfully", 
            "filename": file.filename, 
            "chunks": chunk_count, 
            "uploaded_by": current_user["username"]
    }

@app.post('/ask')
def ask(request: QuestionRequest, 
        current_user=Depends(get_current_user)):
    try:
        answer = ask_question(request.question)
    except ValueError as e:
        raise HTTPException(status_code=400, 
        detail=str(e)
    )
    except Exception as e:
        print("RAG Error:", e)
        raise HTTPException(status_code=500, 
        detail="Error while generating answer"
    )
    return {
        "question": request.question, 
        "answer": answer, 
        "user": current_user["username"]
    }
    