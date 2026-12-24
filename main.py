import logging
import repository
from service.auth_service import login_user, register_user
from service.client_service import (
    get_client_service,
    create_client_service,
    create_bank_account_service,
    create_property_service,
    create_reservation_service,
)
from service.transaction_service import (
    create_transaction,
    get_client_filtered_transactions,
    update_transaction,
    delete_transaction,
    get_transaction_service,
)
from service.reconciliation_service import (
    create_reconciliation_record,
    update_reconciliation_record,
    delete_reconciliation_record,
)
import schemas
from datetime import date

from fastapi import FastAPI, Query, Depends
from fastapi import BackgroundTasks
from sqlalchemy.orm import Session
from dependencies import get_db, get_current_user, require_client_access
from error_handlers import register_exception_handlers

app = FastAPI()
register_exception_handlers(app)


@app.get("/")
def home():
    return {"message": "API is running", "version": "1.0"}


# auth
@app.post(
    "/auth/register", response_model=schemas.RegistrationResponse, status_code=201
)
def registration(data: schemas.RegistrationRequest, db: Session = Depends(get_db)):
    return register_user(db, data)


@app.post("/auth/login", response_model=schemas.LoginResponse)
def login(data: schemas.LoginRequest, db: Session = Depends(get_db)):
    return login_user(db, data)


@app.get("/auth/me", response_model=schemas.UserResponse)
def get_me(current_user=Depends(get_current_user)):
    return schemas.UserResponse(id=current_user.id, email=current_user.email)


# clients
@app.get("/clients/{client_id}")
def get_client_route(
    client_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return get_client_service(db, client_id)


@app.post("/clients", response_model=schemas.ClientResponse, status_code=201)
def create_client_route(
    data: schemas.ClientCreateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_client_service(db, current_user.id, data)


@app.post(
    "/clients/{client_id}/bank-accounts",
    response_model=schemas.BankAccountResponse,
    status_code=201,
)
def create_bank_account_route(
    client_id: int,
    data: schemas.BankAccountCreateRequest,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return create_bank_account_service(db, client_id, data)


@app.get("/clients/{client_id}/properties")
def get_client_properties_route(
    client_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return repository.get_client_properties(db, client_id)


@app.post(
    "/clients/{client_id}/properties",
    response_model=schemas.PropertyResponse,
    status_code=201,
)
def create_property_route(
    client_id: int,
    data: schemas.PropertyCreateRequest,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return create_property_service(db, client_id, data)


@app.get("/clients/{client_id}/bank-accounts")
def get_client_bank_accounts_route(
    client_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return repository.get_client_bank_accounts(db, client_id)


@app.post(
    "/clients/{client_id}/properties/{property_id}/reservations",
    response_model=schemas.ReservationResponse,
    status_code=201,
)
def create_reservation_route(
    client_id: int,
    property_id: int,
    data: schemas.ReservationCreateRequest,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return create_reservation_service(db, client_id, property_id, data)


@app.get("/clients/{client_id}/reservations")
def get_client_reservations_route(
    client_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return repository.get_client_reservations(db, client_id)


# transactions
@app.post(
    "/clients/{client_id}/transactions",
    response_model=schemas.TransactionResponse,
    status_code=201,
)
def create_transaction_route(
    client_id: int,
    transaction_data: schemas.TransactionCreate,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return create_transaction(db, client_id, transaction_data)


@app.put(
    "/clients/{client_id}/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse,
)
def update_transaction_route(
    client_id: int,
    transaction_id: int,
    transaction_data: schemas.TransactionUpdate,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return update_transaction(db, client_id, transaction_id, transaction_data)


@app.delete("/clients/{client_id}/transactions/{transaction_id}")
def delete_transaction_route(
    client_id: int,
    transaction_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return delete_transaction(db, client_id, transaction_id)


@app.get(
    "/clients/{client_id}/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse,
)
def get_transaction_route(
    client_id: int,
    transaction_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return get_transaction_service(db, client_id, transaction_id)


@app.get(
    "/clients/{client_id}/transactions", response_model=schemas.TransactionListResponse
)
def get_transactions_route(
    client_id: int,
    bank_account_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(require_client_access),
    description: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return get_client_filtered_transactions(
        db, client_id, bank_account_id, start_date, end_date, description, limit, offset
    )


# reconciliation records
@app.get(
    "/clients/{client_id}/reconciliation-records",
    response_model=list[schemas.ReconciliationResponse],
)
def get_client_reconciliation_records_route(
    client_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return repository.get_client_reconciliation_records(db, client_id)


@app.post(
    "/clients/{client_id}/reconciliation-records",
    response_model=schemas.ReconciliationResponse,
    status_code=201,
)
def create_reconciliation_record_route(
    client_id: int,
    data: schemas.ReconciliationCreateRequest,
    background_tasks: BackgroundTasks,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return create_reconciliation_record(db, client_id, data, background_tasks)


@app.put(
    "/clients/{client_id}/reconciliation-records/{reconciliation_record_id}",
    response_model=schemas.ReconciliationResponse,
)
def update_reconciliation_record_route(
    client_id: int,
    reconciliation_record_id: int,
    data: schemas.ReconciliationUpdateRequest,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return update_reconciliation_record(
        db, client_id, data.matched_amount, reconciliation_record_id
    )


@app.delete("/clients/{client_id}/reconciliation-records/{reconciliation_record_id}")
def delete_reconciliation_record_route(
    client_id: int,
    reconciliation_record_id: int,
    current_user=Depends(require_client_access),
    db: Session = Depends(get_db),
):
    return delete_reconciliation_record(db, client_id, reconciliation_record_id)
