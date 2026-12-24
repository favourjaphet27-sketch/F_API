from repository import (
    get_bank_account,
    add_transaction,
    get_transaction,
    count_transaction_reconciliation_records,
)
from database import Transaction, BankAccount
from exceptions import (
    BankAccountNotFoundError,
    TransactionNotFoundError,
    TransactionHasReconciliationRecordsError,
)
from schemas import TransactionListResponse
from sqlalchemy import select, func


def create_transaction(db, client_id, data):
    bank_account = get_bank_account(db, client_id, data.bank_account_id)
    if bank_account is not None:
        new_transaction = Transaction(
            bank_account_id=data.bank_account_id,
            txn_date=data.txn_date,
            amount=data.amount,
            description=data.description,
        )  # this creates an sqlalchemy object
    else:
        raise BankAccountNotFoundError("Bank account not found")
    try:
        add_transaction(db, new_transaction)
        db.commit()
        db.refresh(new_transaction)
        return new_transaction
    except Exception:
        db.rollback()
        raise


def get_transaction_service(db, client_id, transaction_id):
    transaction = get_transaction(db, client_id, transaction_id)
    if not transaction:
        raise TransactionNotFoundError("Transaction not found")
    return transaction


def get_client_filtered_transactions(
    db, client_id, bank_account_id, start_date, end_date, description, limit, offset
):
    conditions = [BankAccount.client_id == client_id]
    if bank_account_id is not None:
        conditions.append(Transaction.bank_account_id == bank_account_id)
    if start_date is not None:
        conditions.append(Transaction.txn_date >= start_date)
    if end_date is not None:
        conditions.append(Transaction.txn_date <= end_date)
    if description is not None:
        conditions.append(Transaction.description.ilike(f"%{description}%"))

    statement = (
        select(Transaction).join(BankAccount).where(*conditions)
    )  # The * in front of conditions unpacks the list into separate arguments.
    statement = statement.limit(limit).offset(offset)

    count_statement = (
        select(func.count(Transaction.id)).join(BankAccount).where(*conditions)
    )

    result = db.execute(statement)
    count_result = db.execute(count_statement)

    transactions = result.scalars().all()
    total_count = count_result.scalar_one()

    return TransactionListResponse(
        total=total_count, limit=limit, offset=offset, transactions=transactions
    )


def update_transaction(db, client_id, transaction_id, transaction_data):
    transaction = get_transaction_service(
        db, client_id, transaction_id
    )  # This will raise an error if the transaction does not exist
    bank_account = get_bank_account(db, client_id, transaction_data.bank_account_id)
    if bank_account is None:
        raise BankAccountNotFoundError("Bank account not found")
    amount_changed = transaction_data.amount != transaction.amount
    account_changed = transaction_data.bank_account_id != transaction.bank_account_id

    if transaction.reconciliation_records and (amount_changed or account_changed):
        raise TransactionHasReconciliationRecordsError(
            "Cannot change the amount or bank account of a matched transaction"
        )
    try:
        transaction.bank_account_id = transaction_data.bank_account_id
        transaction.txn_date = transaction_data.txn_date
        transaction.amount = transaction_data.amount
        transaction.description = transaction_data.description

        db.commit()
        db.refresh(transaction)
        return transaction
    except Exception:
        db.rollback()
        raise


def delete_transaction(db, client_id, transaction_id):
    transaction = get_transaction_service(
        db, client_id, transaction_id
    )  # This will raise an error if the transaction does not exist
    count_reconciled_transaction_records = count_transaction_reconciliation_records(
        db, transaction_id
    )
    if count_reconciled_transaction_records > 0:
        raise TransactionHasReconciliationRecordsError(
            f"Transaction {transaction_id} must be unreconciled before deletion."
        )
    try:
        db.delete(transaction)
        db.commit()
        return {"detail": "Transaction deleted successfully"}
    except Exception:
        db.rollback()
        raise
