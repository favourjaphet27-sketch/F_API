from repository import get_client
from exceptions import ClientNotFoundError


def get_client_service(db, client_id):
    client = get_client(db, client_id)
    if not client:
        raise ClientNotFoundError("Client not found")
    return client
