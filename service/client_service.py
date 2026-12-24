from repository import get_client, get_property
from exceptions import ClientNotFoundError, PropertyNotFoundError
from database import Client, UserClient, BankAccount, Property, Reservation


def get_client_service(db, client_id):
    client = get_client(db, client_id)
    if not client:
        raise ClientNotFoundError("Client not found")
    return client


def create_client_service(db, user_id, data):
    client = Client(name=data.name)
    link = UserClient(user_id=user_id, client=client)
    try:
        db.add(link)  # this also adds the client
        db.commit()
        db.refresh(client)
        return client
    except Exception:
        db.rollback()
        raise


def create_bank_account_service(db, client_id, data):
    bank_account = BankAccount(
        client_id=client_id, bank_name=data.bank_name, account_label=data.account_label
    )
    try:
        db.add(bank_account)
        db.commit()
        db.refresh(bank_account)
        return bank_account
    except Exception:
        db.rollback()
        raise


def create_property_service(db, client_id, data):
    new_property = Property(
        client_id=client_id,
        name=data.name,
        city=data.city,
        nightly_rate=data.nightly_rate,
    )
    try:
        db.add(new_property)
        db.commit()
        db.refresh(new_property)
        return new_property
    except Exception:
        db.rollback()
        raise


def create_reservation_service(db, client_id, property_id, data):
    if get_property(db, client_id, property_id) is None:
        raise PropertyNotFoundError("Property not found")
    reservation = Reservation(property_id=property_id, **data.model_dump())
    try:
        db.add(reservation)
        db.commit()
        db.refresh(reservation)
        return reservation
    except Exception:
        db.rollback
        raise
