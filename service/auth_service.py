from repository import get_user_by_email, add_user, get_client
from exceptions import (
    UserAlreadyExistsError,
    InvalidCredentialsError,
)
from security import hash_password, verify_password, create_access_token
from database import User
from schemas import RegistrationResponse, LoginResponse


def register_user(db, data):
    existing_user = get_user_by_email(db, data.email)
    if existing_user:
        raise UserAlreadyExistsError("User already exists")

    password_hash = hash_password(data.password)
    new_user = User(email=data.email, password_hash=password_hash)
    try:
        add_user(db, new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise

    return RegistrationResponse(id=new_user.id, email=new_user.email)


def login_user(db, data):
    user = get_user_by_email(db, data.email)
    if user:
        verified_password = verify_password(data.password, user.password_hash)
        if verified_password:
            access_token = create_access_token(user.id)
            return LoginResponse(access_token=access_token, token_type="bearer")

        raise InvalidCredentialsError("Invalid Credentials")
    else:
        raise InvalidCredentialsError("Invalid credentials")
