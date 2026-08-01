"""Cac thao tac dang nhap / lay thong tin user hien tai."""

import requests

from api.base_client import BaseClient


class AuthApi(BaseClient):
    def login(self, username: str, password: str) -> requests.Response:
        return self.post("/auth/login", json={"username": username, "password": password})

    def get_current_user(self) -> requests.Response:
        """GET /auth/me — can Bearer token trong header."""
        return self.get("/auth/me")
