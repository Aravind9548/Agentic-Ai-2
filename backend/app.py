# backend/app.py
import os
import time
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel
import jwt
from datetime import datetime, timedelta
from fastapi.middleware.cors import CORSMiddleware
import traceback

# Corrected relative imports for Docker environment
from utils import (
    load_env, hash_password, verify_password,
    save_user_record, load_user_record,
    encrypt_profile, decrypt_profile
)
from agent import run_task

load_env()

JWT_SECRET = os.environ.get("JWT_SECRET", "devsecret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60*24

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
app = FastAPI(title="Agentic AI Backend")

# This CORS middleware is correct and MUST be here
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- THIS IS THE NEW "SAFETY NET" ERROR HANDLER ---
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # This will catch any unhandled error in your application
    print("--- Unhandled Exception ---")
    traceback.print_exc() # This prints the full error to your Docker logs
    print("-------------------------")
    # And sends a clean JSON response to the frontend
    return JSONResponse(
        status_code=500,
        content={"detail": f"An internal server error occurred: {exc}"},
    )
# ---------------------------------------------------

class SignupIn(BaseModel):
    username: str
    password: str
    profile: dict

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

@app.post("/signup", status_code=201)
def signup(payload: SignupIn):
    existing = load_user_record(payload.username)
    if existing:
        raise HTTPException(400, "User exists")
    pwd_hash = hash_password(payload.password)
    enc_profile = encrypt_profile(payload.profile)
    record = {"password_hash": pwd_hash, "enc_profile": enc_profile}
    save_user_record(payload.username, record)
    return {"status": "ok", "username": payload.username}

@app.post("/token", response_model=TokenOut)
def login_for_token(form_data: OAuth2PasswordRequestForm = Depends()):
    rec = load_user_record(form_data.username)
    if not rec or not verify_password(form_data.password, rec["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    token = jwt.encode({"sub": form_data.username, "exp": expire}, JWT_SECRET, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    rec = load_user_record(username)
    if not rec:
        raise HTTPException(status_code=401, detail="User not found")
    
    profile = decrypt_profile(rec["enc_profile"])
    return {"username": username, "profile": profile}

class AgentRequest(BaseModel):
    prompt: str
    dry_run: bool = True

@app.post("/agent/run")
def agent_run(req: AgentRequest, user=Depends(get_current_user)):
    prompt = req.prompt
    dry = req.dry_run
    user_profile = user.get("profile") if user else {}
    out = run_task(prompt, user_profile=user_profile, dry_run=dry)
    return {"ok": True, "username": user["username"], "out": out}

@app.get("/users/me/profile")
def read_users_me(user: dict = Depends(get_current_user)):
    return user["profile"]

