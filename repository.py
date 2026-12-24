from sqlalchemy import select, func
from database import (
    BankAccount,
    User,
    Transaction,
    Property,
    Reservation,
    ReconciliationRecord,
    UserClient,
    Client,
)
from sqlalchemy.orm import selectinload


def get_bank_account(db, client_id, bank_account_id):
    statement = select(BankAccount).where(
        BankAccount.id == bank_account_id, BankAccount.client_id == client_id
    )
    result = db.execute(statement)
    bank_account = result.scalar_one_or_none()
    return bank_account


def add_transaction(db, transaction):
    db.add(transaction)
    return transaction


def add_user(db, user):
    db.add(user)
    return user


def get_user_by_email(db, email):
    selection = select(User).where(User.email == email)
    response = db.execute(selection)
    user = response.scalar_one_or_none()
    return user


def get_transaction_reservation_records(db, client_id, data):
    transaction_statement = (
        select(Transaction.amount)
        .join(BankAccount)
        .where(
            Transaction.id == data.transaction_id, BankAccount.client_id == client_id
        )
    )
    reservation_statement = (
        select(Reservation.total_paid)
        .join(Property)
        .where(Reservation.id == data.reservation_id, Property.client_id == client_id)
    )
    transaction_result = db.execute(transaction_statement)
    reservation_result = db.execute(reservation_statement)
    transaction_amount = transaction_result.scalar_one_or_none()
    reservation_amount = reservation_result.scalar_one_or_none()
    return transaction_amount, reservation_amount


def get_already_matched_transaction_reservation(db, data):
    already_matched_transaction_statement = select(
        func.coalesce(func.sum(ReconciliationRecord.matched_amount), 0)
    ).where(ReconciliationRecord.transaction_id == data.transaction_id)

    already_matched_reservation_statement = select(
        func.coalesce(func.sum(ReconciliationRecord.matched_amount), 0)
    ).where(ReconciliationRecord.reservation_id == data.reservation_id)

    transaction_result = db.execute(already_matched_transaction_statement)
    reservation_result = db.execute(already_matched_reservation_statement)
    already_matched_transaction_amount = transaction_result.scalar_one()
    already_matched_reservation_amount = reservation_result.scalar_one()
    return already_matched_transaction_amount, already_matched_reservation_amount


def get_unique_reconciliation_record(db, data):
    unique_statement = select(ReconciliationRecord).where(
        ReconciliationRecord.transaction_id == data.transaction_id,
        ReconciliationRecord.reservation_id == data.reservation_id,
    )
    result = db.execute(unique_statement)
    unique_reconciliation_record = result.scalar_one_or_none()
    return unique_reconciliation_record


def get_excluded_matched_reconciliation_record(
    db,
    reconciliation_record_id,
    transaction_id,
    reservation_id,
):
    # This gets the total matched amount for the transaction and reservation excluding the provided reconciliation_record
    matched_transaction_statement = select(
        func.coalesce(func.sum(ReconciliationRecord.matched_amount), 0)
    ).where(
        ReconciliationRecord.transaction_id == transaction_id,
        ReconciliationRecord.id != reconciliation_record_id,
    )
    matched_reservation_statement = select(
        func.coalesce(func.sum(ReconciliationRecord.matched_amount), 0)
    ).where(
        ReconciliationRecord.reservation_id == reservation_id,
        ReconciliationRecord.id != reconciliation_record_id,
    )

    transaction_result = db.execute(matched_transaction_statement)
    reservation_result = db.execute(matched_reservation_statement)
    matched_transaction_amount = transaction_result.scalar_one()
    matched_reservation_amount = reservation_result.scalar_one()

    return matched_transaction_amount, matched_reservation_amount


def get_client_reconciliation_record(db, client_id, reconciliation_record_id):
    statement = (
        select(ReconciliationRecord)
        .join(Transaction)
        .join(BankAccount)
        .where(
            ReconciliationRecord.id == reconciliation_record_id,
            BankAccount.client_id == client_id,
        )
    )
    result = db.execute(statement)
    reconciliation_record = result.scalar_one_or_none()
    return reconciliation_record


def check_client_access(db, user_id, client_id):
    statement = select(UserClient).where(
        UserClient.user_id == user_id, UserClient.client_id == client_id
    )
    result = db.execute(statement)
    user_client = result.scalar_one_or_none()
    if user_client:
        return True
    return False


def get_client(db, client_id):
    statement = select(Client).where(Client.id == client_id)
    result = db.execute(statement)
    client = result.scalar_one_or_none()
    return client


def get_client_properties(db, client_id):
    statement = select(Property).where(Property.client_id == client_id)
    result = db.execute(statement)
    properties = result.scalars().all()
    return properties


def get_property(db, client_id, property_id):
    statement = select(Property).where(
        Property.id == property_id, Property.client_id == client_id
    )
    return db.execute(statement).scalar_one_or_none()


def get_client_bank_accounts(db, client_id):
    statement = select(BankAccount).where(BankAccount.client_id == client_id)
    result = db.execute(statement)
    bank_accounts = result.scalars().all()
    return bank_accounts


def get_transaction(db, client_id, transaction_id):
    statement = (
        select(Transaction)
        .join(BankAccount)
        .where(Transaction.id == transaction_id, BankAccount.client_id == client_id)
    )
    result = db.execute(statement)
    transaction = result.scalar_one_or_none()
    return transaction


def get_client_transactions(db, client_id):
    statement = (
        select(Transaction).join(BankAccount).where(BankAccount.client_id == client_id)
    )
    result = db.execute(statement)
    transactions = result.scalars().all()
    return transactions


def get_client_reservations(db, client_id):
    statement = (
        select(Reservation).join(Property).where(Property.client_id == client_id)
    )
    result = db.execute(statement)
    reservations = result.scalars().all()
    return reservations


def count_transaction_reconciliation_records(db, transaction_id):
    statement = select(func.count(ReconciliationRecord.id)).where(
        ReconciliationRecord.transaction_id == transaction_id
    )
    result = db.execute(statement)
    record_count = result.scalar_one()
    return record_count


def get_client_reconciliation_records(db, client_id):
    statement = (
        select(ReconciliationRecord)
        .options(
            selectinload(ReconciliationRecord.transaction),
            selectinload(ReconciliationRecord.reservation),
        )
        .join(Transaction)
        .join(BankAccount)
        .where(BankAccount.client_id == client_id)
    )
    result = db.execute(statement)
    reconciliation_records = result.scalars().all()
    return reconciliation_records
