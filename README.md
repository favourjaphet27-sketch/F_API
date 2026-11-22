# F_API

An API I built to help bookkeepers match bank transactions to short-term rental reservations (Airbnb-style payouts). It's built with FastAPI and PostgreSQL.

I built it while learning backend development, so I wrote the code myself and focused on getting the basics right: security, clean structure, and handling real accounting situations.

## What it does

- **Sign up and log in.** Passwords are hashed with Argon2, and logins use JWT tokens.
- **Keeps clients' data separate.** A user can only see and change data for clients they have access to. Asking for another client's data gives a "not found" response.
- **Manages transactions.** Create, view, update and delete bank transactions, with filtering and pagination.
- **Matches money to reservations.** Reconciliation records link a transaction to a reservation. It supports partial matches and split matches, and it never lets you match more than what's left on either side.
- **Protects reconciled data.** A transaction that has been matched can't be deleted until the match is removed.
- **Flags matches for review.** Partial and split matches are written to a log file in the background so a bookkeeper can check them.

## Built with

FastAPI, SQLAlchemy, PostgreSQL, Alembic (database migrations), PyJWT, Argon2

## How the code is organised

- `main.py`: the API routes
- `dependencies.py`: login and client-access checks
- `*_service.py` files: the business rules, split by area (auth, clients, transactions, reconciliation)
- `repository.py`: the database queries
- `database.py`: the table definitions
- `exceptions.py` and `error_handlers.py`: custom errors and how they turn into HTTP responses

Routes call services, and services call the repository, so each file has one job.

## Running it

1. Get the project and go into the folder:
   `git clone <your-repo-url>` then `cd F_API`
2. Create a virtual environment and install the packages:
   `pip install -r requirements.txt`
3. Create a PostgreSQL database.
4. Create a `.env` file in the project folder with your database URL and a secret key for signing login tokens.
5. Set up the tables: `alembic upgrade head`
6. Start the app: `uvicorn main:app --reload`
7. Open `http://127.0.0.1:8000/docs` to try the routes.

## Status

Working and still in progress.
