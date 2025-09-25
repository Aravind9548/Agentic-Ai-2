# backend/utils.py
import json
import os
from cryptography.fernet import Fernet
from passlib.hash import bcrypt

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")

def load_env():
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

def ensure_users_file():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w") as f:
            json.dump({}, f)

def save_user_record(username, record):
    ensure_users_file()
    with open(USERS_FILE, "r+") as f:
        data = json.load(f)
        data[username] = record
        f.seek(0)
        json.dump(data, f)
        f.truncate()

def load_user_record(username):
    ensure_users_file()
    with open(USERS_FILE, "r") as f:
        data = json.load(f)
        return data.get(username)

# password helpers
def hash_password(password):
    return bcrypt.hash(password)

def verify_password(password, hashed):
    return bcrypt.verify(password, hashed)

# encryption helpers for user profile
def get_fernet():
    key = os.environ.get("FERNET_KEY")
    if not key:
        raise RuntimeError("FERNET_KEY not set in env")
    return Fernet(key.encode())

def encrypt_profile(profile_dict):
    f = get_fernet()
    data = json.dumps(profile_dict).encode()
    token = f.encrypt(data)
    return token.decode()

def decrypt_profile(token_str):
    f = get_fernet()
    data = f.decrypt(token_str.encode())
    return json.loads(data.decode())
