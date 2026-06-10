import requests
from enum import Enum

# === Keycloak config ===
KEYCLOAK_URL = "http://localhost:18080/auth"
REALM = "opposite"
CLIENT_ID = "frontend"
CLIENT_SECRET = "QqAoYOjsFIHAe7CDK5hUUZ0alS6llduK"

# === App URL ===
APP_URL = "http://localhost:18081/api/treasure/v1/deposit?offset=0&numberOfRows=20"

class User(Enum):
    FRIEND = ("friend", "friend")
    MEMBER = ("member", "member")
    PRESIDENT = ("president", "president")
    TREASURER = ("treasurer", "treasurer")
    VICE_PRESIDENT = ("vice-president", "vice-president")

    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password

def get_token(user: User):
    url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"

    data = {
        "grant_type": "password",
        "client_id": CLIENT_ID,
        "username": user.username,
        "password": user.password,
    }

    # client_secret нужен только для confidential clients
    # if CLIENT_SECRET:
    #     data["client_secret"] = CLIENT_SECRET

    response = requests.post(url, data=data)
    response.raise_for_status()

    token = response.json()["access_token"]
    return token


def call_app(token: str):
    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = requests.get(APP_URL, headers=headers)

    print("Status:", response.status_code)
    print("Response:", response.text)


if __name__ == "__main__":
    token = get_token(User.TREASURER)
    print(token)
    call_app(token)