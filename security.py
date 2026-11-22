import jwt
import os
from dotenv import load_dotenv
from exceptions import InvalidCredentialsError
from jwt.exceptions import InvalidTokenError
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from datetime import datetime, timedelta, timezone

ph = PasswordHasher()
load_dotenv()


def hash_password(password):
    password_hash = ph.hash(password)
    return password_hash


def verify_password(password, password_hash):
    try:
        v_password = ph.verify(password_hash, password)
    except VerificationError:
        v_password = False
    return v_password


SECRET_KEY = os.getenv("JWT_SECRET_KEY")


def create_access_token(user_id):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token


def decode_access_token(token):
    # Decodes the payload and automatically verifies the signature + 'exp' expiration tim
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("sub")
        return user_id
    except InvalidTokenError as exc:
        raise InvalidCredentialsError("Invalid credentials") from exc
