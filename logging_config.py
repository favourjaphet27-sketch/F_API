import logging

logging.basicConfig(
    filename="reconciliation.log",
    level=logging.WARNING,
    format="%(asctime)s %(levelname)s %(message)s",
)


def log_review_needed(
    reconciliation_record_id, transaction_id, reservation_id, matched_amount, reason
):
    logging.warning(
        f"Reconciliation record {reconciliation_record_id} requires review for {reason}. Transaction id : {transaction_id}, Reservation id: {reservation_id}, Matched amount: {matched_amount}"
    )
