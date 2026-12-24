from fastapi.responses import JSONResponse
import exceptions


def register_exception_handlers(app):
    @app.exception_handler(exceptions.BankAccountNotFoundError)
    def handle_bank_account_not_found(request, exc):
        # fastapi provides the request object and the exception raised
        return JSONResponse(
            status_code=404, content={"detail": "Bank account not found"}
        )

    @app.exception_handler(exceptions.UserAlreadyExistsError)
    def handle_user_already_exists(request, exc):
        return JSONResponse(status_code=409, content={"detail": "User already exists"})

    @app.exception_handler(exceptions.InvalidCredentialsError)
    def handle_invalid_credentials(request, exc):
        return JSONResponse(status_code=401, content={"detail": str(exc)})

    @app.exception_handler(exceptions.ClientAccessDeniedError)
    def handle_client_access_denied(request, exc):
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(exceptions.ClientNotFoundError)
    def handle_client_not_found(request, exc):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(exceptions.TransactionNotFoundError)
    def handle_transaction_not_found(request, exc):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(exceptions.ReservationNotFoundError)
    def handle_reservation_not_found(request, exc):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(exceptions.GreaterThanRemainingTransactionAmountError)
    def handle_greater_than_remaining_transaction_amount(request, exc):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(exceptions.GreaterThanRemainingReservationAmountError)
    def handle_greater_than_remaining_reservation_amount(request, exc):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(exceptions.ReconciliationRecordAlreadyExistsError)
    def handle_reconciliation_record_already_exists(request, exc):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(exceptions.ReconciliationRecordNotFoundError)
    def handle_reconciliation_record_not_found(request, exc):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(exceptions.TransactionHasReconciliationRecordsError)
    def handle_transaction_has_reconciliation_record(request, exc):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(exceptions.PropertyNotFoundError)
    def handle_property_not_found_error(request, exc):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
