from database import BankAccount, Client, UserClient


def create_user_and_login(test_client, email, password):
    response = test_client.post(
        "/auth/register", json={"email": email, "password": password}
    )
    assert response.status_code == 201
    logged_in_response = test_client.post(
        "/auth/login", json={"email": email, "password": password}
    )
    assert logged_in_response.status_code == 200
    return logged_in_response.json()["access_token"], response.json()["id"]


def create_client_with_bank_account(db_session, client_name):
    client = Client(name=client_name)
    db_session.add(client)
    db_session.commit()
    db_session.refresh(client)
    client_id = client.id
    assert client is not None
    assert client_id is not None
    bank_account = BankAccount(
        client_id=client_id, account_label="123456789", bank_name="Bank of Test"
    )
    db_session.add(bank_account)
    db_session.commit()
    db_session.refresh(bank_account)
    bank_account_id = bank_account.id
    assert bank_account_id is not None
    return client_id, bank_account_id


def create_user_client(db_session, user_id, client_id):
    user_client = UserClient(user_id=user_id, client_id=client_id)
    db_session.add(user_client)
    db_session.commit()
    db_session.refresh(user_client)
