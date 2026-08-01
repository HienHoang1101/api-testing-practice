"""Cac thao tac tren resource /users.

Moi ham o day tuong ung 1 endpoint. Ham chi GUI request va TRA VE response —
tuyet doi khong assert o day. Assert la viec cua file test.
"""

import requests

from api.base_client import BaseClient


class UsersApi(BaseClient):
    def get_user(self, user_id) -> requests.Response:
        return self.get(f"/users/{user_id}")

    def list_users(self, limit: int | None = None, skip: int | None = None) -> requests.Response:
        params = {}
        if limit is not None:
            params["limit"] = limit
        if skip is not None:
            params["skip"] = skip
        return self.get("/users", params=params)

    def search_users(self, keyword: str) -> requests.Response:
        return self.get("/users/search", params={"q": keyword})

    def create_user(self, payload: dict) -> requests.Response:
        return self.post("/users/add", json=payload)

    def update_user(self, user_id, payload: dict) -> requests.Response:
        return self.put(f"/users/{user_id}", json=payload)

    def delete_user(self, user_id) -> requests.Response:
        return self.delete(f"/users/{user_id}")
