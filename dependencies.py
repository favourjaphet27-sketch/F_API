from fastapi import Depends
from requests import Session
from database import SessionLocal, User
from exceptions import InvalidCredentialsError, ClientAccessDeniedError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from security import decode_access_token
from repository import check_client_access

security = HTTPBearer()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    user_id = decode_access_token(credentials.credentials)
    user_id = int(user_id)
    statement = select(User).where(User.id == user_id)
    result = db.execute(statement)
    current_user = result.scalar_one_or_none()
    if not current_user:
        raise InvalidCredentialsError("Invalid credentials")
    return current_user


def require_client_access(
    client_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    client_access = check_client_access(db, current_user.id, client_id)
    if not client_access:
        raise ClientAccessDeniedError("Client access denied")
    return current_user
