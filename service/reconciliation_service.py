from repository import (
    get_transaction_reservation_records,
    get_already_matched_transaction_reservation,
    get_unique_reconciliation_record,
    get_client_reconciliation_record,
    get_excluded_matched_reconciliation_record,
)
from exceptions import (
    TransactionNotFoundError,
    ReservationNotFoundError,
    GreaterThanRemainingReservationAmountError,
    GreaterThanRemainingTransactionAmountError,
    ReconciliationRecordAlreadyExistsError,
    ReconciliationRecordNotFoundError,
)
from database import ReconciliationRecord
from logging_config import log_review_needed


def get_remaining_transaction_reservation_amount(
    transaction_amount,
    reservation_amount,
    already_matched_transaction_amount,
    already_matched_reservation_amount,
):
    remaining_transaction_amount = (
        transaction_amount - already_matched_transaction_amount
    )
    remaining_reservation_amount = (
        reservation_amount - already_matched_reservation_amount
    )
    return remaining_transaction_amount, remaining_reservation_amount


def create_reconciliation_record(db, client_id, data, background_tasks):
    transaction_amount, reservation_amount = get_transaction_reservation_records(
        db, client_id, data
    )
    if transaction_amount is None:
        raise TransactionNotFoundError("Transaction not found")
    if reservation_amount is None:
        raise ReservationNotFoundError("Reservation not found")

    already_matched_transaction_amount, already_matched_reservation_amount = (
        get_already_matched_transaction_reservation(db, data)
    )
    remaining_transaction_amount, remaining_reservation_amount = (
        get_remaining_transaction_reservation_amount(
            transaction_amount,
            reservation_amount,
            already_matched_transaction_amount,
            already_matched_reservation_amount,
        )
    )

    if data.matched_amount > remaining_transaction_amount:
        raise GreaterThanRemainingTransactionAmountError(
            f"Matched amount {data.matched_amount}> remaining transaction amount ({remaining_transaction_amount}) for transaction {data.transaction_id}"
        )
    if data.matched_amount > remaining_reservation_amount:
        raise GreaterThanRemainingReservationAmountError(
            f"Matched amount {data.matched_amount} > remaining reservation amount ({remaining_reservation_amount}) for reservation {data.reservation_id}"
        )

    unique_reconciliation_record = get_unique_reconciliation_record(db, data)
    if unique_reconciliation_record:
        raise ReconciliationRecordAlreadyExistsError(
            "Reconciliation record already exists"
        )

    is_split = already_matched_transaction_amount > 0
    is_partial = data.matched_amount < remaining_transaction_amount

    try:
        reconciliation_record = ReconciliationRecord(
            transaction_id=data.transaction_id,
            reservation_id=data.reservation_id,
            matched_amount=data.matched_amount,
        )
        db.add(reconciliation_record)
        db.commit()
        db.refresh(reconciliation_record)
        if is_split or is_partial:
            reason = "Transaction is a split or partial match"
            background_tasks.add_task(
                log_review_needed,
                reconciliation_record.id,
                data.transaction_id,
                data.reservation_id,
                data.matched_amount,
                reason,
            )
        return reconciliation_record
    except Exception:
        db.rollback()
        raise


def update_reconciliation_record(
    db, client_id, matched_amount, reconciliation_record_id
):
    reconciliation_record = get_client_reconciliation_record(
        db, client_id, reconciliation_record_id
    )

    if reconciliation_record is None:
        raise ReconciliationRecordNotFoundError("Reconciliation record does not exist")

    matched_transaction_amount, matched_reservation_amount = (
        get_excluded_matched_reconciliation_record(
            db,
            reconciliation_record.id,
            reconciliation_record.transaction_id,
            reconciliation_record.reservation_id,
        )
    )

    remaining_transaction_amount = (
        reconciliation_record.transaction.amount - matched_transaction_amount
    )
    remaining_reservation_amount = (
        reconciliation_record.reservation.total_paid - matched_reservation_amount
    )

    if matched_amount > remaining_transaction_amount:
        raise GreaterThanRemainingTransactionAmountError(
            f"Matched amount {matched_amount}> remaining transaction amount ({remaining_transaction_amount}) for transaction {reconciliation_record.transaction_id}"
        )
    if matched_amount > remaining_reservation_amount:
        raise GreaterThanRemainingReservationAmountError(
            f"Matched amount {matched_amount} > remaining reservation amount ({remaining_reservation_amount}) for reservation {reconciliation_record.reservation_id}"
        )
    try:
        reconciliation_record.matched_amount = matched_amount
        db.commit()
        return reconciliation_record
    except Exception:
        db.rollback()
        raise


def delete_reconciliation_record(db, client_id, reconciliation_record_id):
    reconciliation_record = get_client_reconciliation_record(
        db, client_id, reconciliation_record_id
    )
    if reconciliation_record is None:
        raise ReconciliationRecordNotFoundError("Reconciliation record does not exist")
    try:
        db.delete(reconciliation_record)
        db.commit()
        return {
            "detail": f"Reconciliation record {reconciliation_record.id} deleted successfully"
        }
    except Exception:
        db.rollback()
        raise
