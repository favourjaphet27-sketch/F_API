class BankAccountNotFoundError(Exception):
    pass


class UserAlreadyExistsError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class ClientAccessDeniedError(Exception):
    pass


class ClientNotFoundError(Exception):
    pass


class TransactionNotFoundError(Exception):
    pass


class ReservationNotFoundError(Exception):
    pass


class GreaterThanRemainingTransactionAmountError(Exception):
    pass


class GreaterThanRemainingReservationAmountError(Exception):
    pass


class ReconciliationRecordAlreadyExistsError(Exception):
    pass


class ReconciliationRecordNotFoundError(Exception):
    pass


class TransactionHasReconciliationRecordsError(Exception):
    pass


class PropertyNotFoundError(Exception):
    pass
