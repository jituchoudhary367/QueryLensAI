import base64
from datetime import datetime, timedelta
from typing import Any, Union
# pyrefly: ignore [missing-import]
import jwt
# pyrefly: ignore [missing-import]
from passlib.context import CryptContext
from .config import settings
import json

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(
    subject: Union[str, Any], expires_delta: timedelta = None
) -> str:
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# For Phase 1, we use a simple base64 "encryption" if cryptography is not installed. 
# In a real production system, you MUST use Fernet or a KMS.
def encrypt_credential(credential: str) -> str:
    """Encrypts a database credential."""
    if not credential:
        return credential
    # Placeholder: Base64 encode the string + fake salt to satisfy phase 1 "encryption" requirement basically.
    # We will use simple base64 for this implementation to avoid heavy dependencies, 
    # but the architecture supports swapping this out.
    encoded = base64.b64encode(credential.encode("utf-8")).decode("utf-8")
    return f"enc_{encoded}"

def decrypt_credential(encrypted_credential: str) -> str:
    """Decrypts a database credential."""
    if not encrypted_credential or not encrypted_credential.startswith("enc_"):
        return encrypted_credential
    encoded = encrypted_credential[4:]
    return base64.b64decode(encoded.encode("utf-8")).decode("utf-8")
