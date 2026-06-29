import json
import requests
import argparse
from datetime import datetime, timezone
from enum import Enum

APP_BASE_URL = "http://localhost:18081/api/treasure/v1"
KEYCLOAK_BASE_URL = "http://localhost:18080/auth"
REALM = "opposite"
CLIENT_ID = "frontend"


class FuzzerType(Enum):
    DELETE_DEPOSIT = ("DELETE", "/deposit", None, ["uuid"])
    CREATE_DEPOSIT = ("POST", "/deposit", None, ["object"])
    UPDATE_DEPOSIT = ("PUT", "/deposit", None, ["object"])
    GET_DEPOSIT = ("GET", "/deposit", None, ["uuid"])
    GET_PAGE_DEPOSIT = ("GET", "/deposit", None, ["params"])
    GET_DEPOSIT_DEBTS = ("GET", "/deposit", "/debts", ["params", "uuid"])

    DELETE_EVENT = ("DELETE", "/event", None, ["uuid"])
    CREATE_EVENT = ("POST", "/event", None, ["object"])
    UPDATE_EVENT = ("PUT", "/event", None,[ "object"])
    GET_EVENT = ("GET", "/event", None, ["uuid"])
    GET_PAGE_EVENT = ("GET", "/event", None, ["params"])
    GET_EVENT_DEBTORS = ("GET", "/event", "/debtors", ["params", "uuid"])

    DELETE_TRANSACTION = ("DELETE", "/transaction", None, ["uuid"])
    CREATE_TRANSACTION = ("POST", "/transaction", None, ["object"])
    UPDATE_TRANSACTION = ("PUT", "/transaction", None, ["object"])
    GET_TRANSACTION = ("GET", "/transaction", None, ["uuid"])
    GET_PAGE_TRANSACTION = ("GET", "/transaction", None, ["params"])

    def __init__(self, method: str, path: str, suffix: str, needs: list[str]):
        self.method = method
        self.path = path
        self.suffix = suffix
        self.needs = needs



new_event = {
    "name": "Событие",
    "contribution": 0.0,
    "deadline": datetime.now(timezone.utc).isoformat(),
    "author": {
        "uuid": "",
        "name": ""
    }
}

new_deposit = {
    "uuid": "",
    "username": "9146381079",
    "firstName": "Анатолий",
    "lastName": "Похресный",
    "patronymic": "Константинович",
    "deposit": "0.0",
    "email": "a.k.pohresniy@gmail.com",
    "birthday": datetime.now(timezone.utc).isoformat(),
    "joiningDate": datetime.now(timezone.utc).isoformat(),
    "position": "MEMBER"
}


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--username",
        help="Username",
    )
    parser.add_argument(
        "--password",
        help="Password",
    )

    parser.add_argument(
        "--method",
        type=str,
        choices=[f.name for f in FuzzerType],
        required=True,
        help="Which operation to run",
    )
    parser.add_argument(
        "--object",
        type=str,
        help="JSON body for CREATE/UPDATE",
    )
    parser.add_argument(
        "--params",
        type=str,
        help="Query params for GET/DELETE (key=value&...)",
    )
    parser.add_argument(
        "--uuid",
        type=str,
        help="UUID for GET/DELETE",
    )

    return parser.parse_args()


def get_token(username: str, password: str):
    if username is None or password is None:
        return None
    url = f"{KEYCLOAK_BASE_URL}/realms/{REALM}/protocol/openid-connect/token"
    data = {
        "grant_type": "password",
        "client_id": CLIENT_ID,
        "username": username,
        "password": password,
    }
    response = requests.post(url, data=data)
    response.raise_for_status()
    return response.json()["access_token"]


def call_api(endpoint: str, method: str = "GET", token = None, json=None, params=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    url = f"{APP_BASE_URL}{endpoint}"
    response = requests.request(method, url, headers=headers, json=json, params=params)
    print("Status:", response.status_code)
    print("Response:", response.text)
    return response


if __name__ == "__main__":
    args = parse_args()
    ftype = FuzzerType[args.method]

    # fool-proof check
    for need in ftype.needs:
        if need == "uuid" and not args.uuid:
            raise SystemExit("--uuid required")
        if need == "object" and not args.object:
            raise SystemExit("--object required")
        if need == "params" and not args.params:
            raise SystemExit("--params required")

    endpoint = ftype.path
    if args.uuid:
        endpoint = f"{endpoint}/{args.uuid}"
    if ftype.suffix:
        endpoint += ftype.suffix

    token = get_token(args.username, args.password)

    print(f"Token: {token}")

    body = json.loads(args.object.strip()) if args.object and args.object.strip() else None
    params = dict(p.split("=", 1) for p in args.params.split("&")) if args.params else None

    call_api(endpoint, ftype.method, token, body, params)
