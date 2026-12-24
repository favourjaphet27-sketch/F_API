from database import Transaction
from sqlalchemy import select
from tests.conftest import db_session
from tests.helpers import (
    create_user_and_login,
    create_client_with_bank_account,
    create_user_client,
)


def test_home(test_client):
    response = test_client.get("/")
    assert response.status_code == 200


def test_create_user_and_login(test_client):
    email = "test@example.com"
    password = "password123"
    access_token, user_id = create_user_and_login(test_client, email, password)
    assert access_token is not None
    assert user_id is not None


def test_setup_one_user_and_client(db_session, test_client):
    email_1 = "test1@example.com"
    password_1 = "password123"
    token_a, user_id = create_user_and_login(test_client, email_1, password_1)
    client_id, bank_account_id = create_client_with_bank_account(
        db_session, "Test Client 1"
    )
    create_user_client(db_session, user_id, client_id)
    assert user_id is not None
    assert client_id is not None


def test_get_own_transaction_returns_200(db_session, test_client, two_users_setup):
    setup_data = two_users_setup
    user_b = setup_data["user_b"]
    client_b_id = setup_data["client_b_id"]
    transaction_id = setup_data["transaction_id"]

    get_transactions_response = test_client.get(
        f"/clients/{client_b_id}/transactions/{transaction_id}", headers=user_b
    )
    assert get_transactions_response.status_code == 200


def test_get_other_clients_transaction_returns_404(
    db_session, test_client, two_users_setup
):
    setup_data = two_users_setup
    user_a = setup_data["user_a"]
    client_a_id = setup_data["client_a_id"]
    transaction_id = setup_data["transaction_id"]

    get_transactions_response = test_client.get(
        f"/clients/{client_a_id}/transactions/{transaction_id}", headers=user_a
    )
    assert get_transactions_response.status_code == 404


def test_put_other_clients_transaction_returns_404(
    db_session, test_client, two_users_setup
):
    setup_data = two_users_setup
    user_a = setup_data["user_a"]
    client_a_id = setup_data["client_a_id"]
    transaction_id = setup_data["transaction_id"]

    put_transaction_response = test_client.put(
        f"/clients/{client_a_id}/transactions/{transaction_id}",
        headers=user_a,
        json={
            "bank_account_id": setup_data["bank_account_a_id"],
            "txn_date": "2026-08-20",
            "amount": 100.00,
            "description": "Updated Transaction",
        },
    )
    assert put_transaction_response.status_code == 404
    db_session.expire_all()  # Expire all instances to ensure fresh data is fetched from the database
    statement = select(Transaction).where(Transaction.id == transaction_id)
    r = db_session.execute(statement)
    transaction_result = r.scalar_one_or_none()
    assert (
        transaction_result.description == "Test Transaction 1"
    )  # Ensure the transaction desc was not updated
    assert (
        transaction_result.bank_account_id == setup_data["bank_account_b_id"]
    )  # Ensure the bank account was not updated
    assert transaction_result.amount == 100.00  # Ensure the amount was not updated


def test_delete_other_clients_transaction_returns_404(
    db_session, test_client, two_users_setup
):
    setup_data = two_users_setup
    user_a = setup_data["user_a"]
    client_a_id = setup_data["client_a_id"]
    transaction_id = setup_data["transaction_id"]

    delete_transaction_response = test_client.delete(
        f"/clients/{client_a_id}/transactions/{transaction_id}", headers=user_a
    )
    assert delete_transaction_response.status_code == 404
    db_session.expire_all()  # Expire all instances to ensure fresh data is fetched from the database
    statement = select(Transaction).where(Transaction.id == transaction_id)
    r = db_session.execute(statement)
    transaction_result = r.scalar_one_or_none()
    assert transaction_result is not None  # Ensure the transaction was not deleted


def test_get_with_other_client_id_returns_403(db_session, test_client, two_users_setup):
    setup_data = two_users_setup
    user_a = setup_data["user_a"]
    client_b_id = setup_data["client_b_id"]
    transaction_id = setup_data["transaction_id"]

    get_transactions_response_3 = test_client.get(
        f"/clients/{client_b_id}/transactions/{transaction_id}", headers=user_a
    )
    assert get_transactions_response_3.status_code == 403


def test_put_with_other_client_id_returns_403(db_session, test_client, two_users_setup):
    setup_data = two_users_setup
    user_a = setup_data["user_a"]
    client_b_id = setup_data["client_b_id"]
    transaction_id = setup_data["transaction_id"]

    put_transaction_response_2 = test_client.put(
        f"/clients/{client_b_id}/transactions/{transaction_id}",
        headers=user_a,
        json={
            "bank_account_id": setup_data["bank_account_b_id"],
            "txn_date": "2026-08-20",
            "amount": 100.0,
            "description": "Updated Transaction",
        },
    )
    assert put_transaction_response_2.status_code == 403


def test_delete_with_other_client_id_returns_403(
    db_session, test_client, two_users_setup
):
    setup_data = two_users_setup
    user_a = setup_data["user_a"]
    client_b_id = setup_data["client_b_id"]
    transaction_id = setup_data["transaction_id"]

    delete_transaction_response_2 = test_client.delete(
        f"/clients/{client_b_id}/transactions/{transaction_id}", headers=user_a
    )
    assert delete_transaction_response_2.status_code == 403
