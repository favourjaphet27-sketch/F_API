import os
from fastapi.testclient import TestClient
import pytest
from datetime import date
from decimal import Decimal
from database import Base
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
from tests.helpers import (
    create_user_and_login,
    create_client_with_bank_account,
    create_user_client,
)
from database import Transaction
from dependencies import get_db
from main import app

load_dotenv()
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
if not TEST_DATABASE_URL:
    raise ValueError("TEST_DATABASE_URL environment variable is not set.")
if TEST_DATABASE_URL == os.getenv("DATABASE_URL"):
    raise ValueError("TEST_DATABASE_URL should not be the same as DATABASE_URL.")
test_engine = create_engine(TEST_DATABASE_URL)
TestSessionLocal = sessionmaker(bind=test_engine)


def get_test_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def create_table():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def test_client(create_table):
    app.dependency_overrides[get_db] = get_test_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def db_session(create_table):
    test_db = TestSessionLocal()
    try:
        yield test_db
    finally:
        test_db.close()


@pytest.fixture
def two_users_setup(db_session, test_client):
    email_1 = "test1@example.com"
    password_1 = "password123"
    token_a, user_id = create_user_and_login(test_client, email_1, password_1)
    client_a_id, bank_account_a_id = create_client_with_bank_account(
        db_session, "Test Client 1"
    )
    create_user_client(db_session, user_id, client_a_id)

    email_2 = "test2@example.com"
    password_2 = "password123"
    token_b, user_id_2 = create_user_and_login(test_client, email_2, password_2)
    client_b_id, bank_account_b_id = create_client_with_bank_account(
        db_session, "Test Client 2"
    )
    create_user_client(db_session, user_id_2, client_b_id)

    transaction = Transaction(
        txn_date=date(2026, 8, 20),
        amount=Decimal("100.00"),
        bank_account_id=bank_account_b_id,
        description="Test Transaction 1",
    )
    db_session.add(transaction)
    db_session.commit()
    db_session.refresh(transaction)
    user_a = {"Authorization": f"Bearer {token_a}"}
    user_b = {"Authorization": f"Bearer {token_b}"}
    transaction_id = transaction.id
    return {
        "user_a": user_a,
        "user_b": user_b,
        "client_a_id": client_a_id,
        "client_b_id": client_b_id,
        "bank_account_a_id": bank_account_a_id,
        "bank_account_b_id": bank_account_b_id,
        "transaction_id": transaction_id,
    }
