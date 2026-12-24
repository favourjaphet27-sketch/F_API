from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field, ConfigDict, model_validator


class RegistrationRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class RegistrationResponse(BaseModel):
    id: int
    email: EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    id: str
    email: EmailStr


class TransactionCreate(BaseModel):
    # model_config = ConfigDict(strict=True)
    bank_account_id: int
    txn_date: date
    amount: Decimal
    description: str = Field(min_length=1, max_length=255)
    reference: str | None = None


class BankAccountSummary(BaseModel):
    id: int
    bank_name: str


class TransactionResponse(BaseModel):
    id: int
    txn_date: date
    description: str | None
    amount: Decimal
    bank_account: BankAccountSummary

    model_config = ConfigDict(
        from_attributes=True
    )  # this tells pydantic to read the attributes from the SQLAlchemy model instance and populate the fields of the Pydantic model accordingly.


class TransactionListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    transactions: list[TransactionResponse]


class TransactionUpdate(BaseModel):
    bank_account_id: int
    txn_date: date
    amount: Decimal
    description: str = Field(min_length=1, max_length=255)


class ReservationCreateRequest(BaseModel):
    guest_name: str | None = None
    check_in: date
    check_out: date
    total_paid: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    @model_validator(mode="after")
    def check_dates(self):
        if self.check_out <= self.check_in:
            raise ValueError("checkout must be after checkin")
        return self


class ReservationResponse(BaseModel):
    id: int
    checkin: date
    checkout: date
    total_paid: Decimal
    model_config = ConfigDict(from_attributes=True)


class ReconciliationResponse(BaseModel):
    id: int
    matched_amount: Decimal
    transaction: TransactionResponse
    reservation: ReservationResponse
    model_config = ConfigDict(from_attributes=True)


class ReconciliationCreateRequest(BaseModel):
    transaction_id: int
    reservation_id: int
    matched_amount: Decimal = Field(gt=0)  # gt stands for greater than


class ReconciliationUpdateRequest(BaseModel):
    matched_amount: Decimal = Field(gt=0)


class ClientCreateRequest(BaseModel):
    name: str = Field(min_length=1)


class ClientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class BankAccountCreateRequest(BaseModel):
    bank_name: str = Field(min_length=1)
    account_label: str | None = None


class BankAccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bank_name: str
    account_label: str | None


class PropertyCreateRequest(BaseModel):
    name: str = Field(min_length=1)
    city: str | None = None
    nightly_rate: Decimal | None = Field(
        default=None, gt=0, max_digits=10, decimal_places=2
    )


class PropertyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    city: str | None
    nightly_rate: Decimal | None
    active: bool | None
