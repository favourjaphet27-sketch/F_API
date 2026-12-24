import os
from datetime import date, datetime
from decimal import Decimal
from dotenv import load_dotenv

from sqlalchemy import Date, ForeignKey, Numeric, Text, Integer, DateTime, Boolean, text
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    sessionmaker,
    mapped_column,
    relationship,
)
from sqlalchemy import create_engine, CheckConstraint, UniqueConstraint

load_dotenv()  # Load environment variables from .env file

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("clients.id"))
    bank_name: Mapped[str | None] = mapped_column(Text)
    account_label: Mapped[str | None] = mapped_column(Text)
    transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction", back_populates="bank_account"
    )  # this links the related transactions (table) associated with this bank and let's sqlalchemy navigate using python objects, back populate describes the name of the relationship attribute on the other class
    client: Mapped["Client"] = relationship("Client", back_populates="bank_accounts")


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_account_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("bank_accounts.id")
    )
    txn_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    bank_account: Mapped[BankAccount] = relationship(
        "BankAccount", back_populates="transactions"
    )  # this links the bankaccount object
    reconciliation_records: Mapped[list["ReconciliationRecord"]] = relationship(
        "ReconciliationRecord", back_populates="transaction"
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    user_clients: Mapped[list["UserClient"]] = relationship(
        "UserClient", back_populates="user"
    )


class UserClient(Base):
    __tablename__ = "user_clients"
    __table_args__ = (UniqueConstraint("user_id", "client_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("clients.id"))
    user: Mapped["User"] = relationship("User", back_populates="user_clients")
    client: Mapped["Client"] = relationship("Client", back_populates="user_clients")


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=text("now()")
    )
    user_clients: Mapped[list["UserClient"]] = relationship(
        "UserClient", back_populates="client"
    )
    bank_accounts: Mapped[list["BankAccount"]] = relationship(
        "BankAccount", back_populates="client"
    )
    properties: Mapped[list["Property"]] = relationship(
        "Property", back_populates="client"
    )


class Property(Base):
    __tablename__ = "properties"
    __table_args__ = (CheckConstraint("nightly_rate > 0"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("clients.id"))
    name: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str | None] = mapped_column(Text)
    nightly_rate: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    active: Mapped[bool | None] = mapped_column(Boolean, server_default="true")
    client: Mapped["Client"] = relationship("Client", back_populates="properties")
    reservations: Mapped[list["Reservation"]] = relationship(
        "Reservation", back_populates="property"
    )


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = (CheckConstraint("checkout > checkin"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(Integer, ForeignKey("properties.id"))
    guest_name: Mapped[str | None] = mapped_column(Text)
    checkin: Mapped[date] = mapped_column(Date, nullable=False)
    checkout: Mapped[date] = mapped_column(Date, nullable=False)
    total_paid: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    property: Mapped["Property"] = relationship(
        "Property", back_populates="reservations"
    )
    reconciliation_records: Mapped[list["ReconciliationRecord"]] = relationship(
        "ReconciliationRecord", back_populates="reservation"
    )


class ReconciliationRecord(Base):
    __tablename__ = "reconciliation_records"
    __table_args__ = (
        CheckConstraint("matched_amount > 0"),
        UniqueConstraint("transaction_id", "reservation_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transaction_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("transactions.id", ondelete="RESTRICT")
    )
    reservation_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("reservations.id", ondelete="RESTRICT")
    )
    matched_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    transaction: Mapped["Transaction"] = relationship(
        "Transaction", back_populates="reconciliation_records"
    )
    reservation: Mapped["Reservation"] = relationship(
        "Reservation", back_populates="reconciliation_records"
    )
