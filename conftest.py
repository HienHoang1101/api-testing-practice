"""Fixture dung chung cho toan bo test.

conftest.py la file dac biet: pytest tu dong nap, khong can import.
Fixture = doan chuan bi du lieu/doi tuong truoc khi test chay
(va don dep sau khi test xong).
"""

import json
from pathlib import Path

import pytest

from api.auth_api import AuthApi
from api.users_api import UsersApi
from config import settings

ROOT = Path(__file__).parent


# ---------------------------------------------------------------- API clients

@pytest.fixture(scope="session")
def users_api() -> UsersApi:
    """Client goi cac endpoint /users. scope=session -> tao 1 lan cho ca bo test."""
    return UsersApi()


@pytest.fixture(scope="session")
def auth_api() -> AuthApi:
    return AuthApi()


# ---------------------------------------------------------------- Auth

@pytest.fixture(scope="session")
def access_token(auth_api: AuthApi) -> str:
    """Dang nhap 1 lan duy nhat, dung lai token cho moi test can auth.

    Day la ky thuat quan trong: dang nhap lai o tung test vua cham
    vua de bi API chan vi goi qua nhieu (rate limit).
    """
    response = auth_api.login(settings.API_USERNAME, settings.API_PASSWORD)
    assert response.status_code == 200, f"Dang nhap that bai: {response.text}"
    return response.json()["accessToken"]


@pytest.fixture
def authed_api(access_token: str) -> AuthApi:
    """Client da gan san token, dung cho cac test yeu cau dang nhap."""
    client = AuthApi()
    client.set_token(access_token)
    return client


@pytest.fixture
def fresh_auth_api() -> AuthApi:
    """Client HOAN TOAN SACH: khong token, khong cookie, chua tung dang nhap.

    Vi sao can fixture rieng nay?
    `requests.Session` tu dong luu cookie. Khi dang nhap, server tra ve cookie
    accessToken -> session do van "dang dang nhap" o nhung request sau,
    du ban khong he gan header Authorization.

    Neu dung chung client `auth_api` (scope=session) de test "khong gui token",
    test se PASS SAI: no nhan 200 vi con cookie tu lan dang nhap truoc.
    Bai hoc: test phan quyen bat buoc phai chay tren client sach.
    """
    return AuthApi()


# ---------------------------------------------------------------- Du lieu

@pytest.fixture(scope="session")
def user_schema() -> dict:
    """Nap JSON Schema dung de validate cau truc response."""
    return json.loads((ROOT / "schemas" / "user_schema.json").read_text(encoding="utf-8"))


@pytest.fixture
def new_user_payload() -> dict:
    """Payload hop le de tao user moi."""
    return {
        "firstName": "Hien",
        "lastName": "Hoang",
        "age": 25,
        "gender": "female",
        "email": "hien.hoang@example.com",
        "phone": "+84 912-345-678",
        "username": "hienh",
    }
