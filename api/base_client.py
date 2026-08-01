"""Lop nen cho moi API client.

Y tuong quan trong nhat cua framework: file test KHONG goi requests truc tiep.
File test goi cac ham co ten nghiep vu (get_user, login...), con viec ghep URL,
gan header, dat timeout, in log thi nam o day.

Loi ich: khi API doi (vi du them header bat buoc), ban sua 1 cho o day
thay vi sua 200 file test.
"""

import requests

from config import settings


class BaseClient:
    def __init__(self, base_url: str | None = None, token: str | None = None):
        self.base_url = (base_url or settings.BASE_URL).rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if token:
            self.set_token(token)

    def set_token(self, token: str) -> None:
        """Gan Bearer token cho moi request sau do cua client nay."""
        self.session.headers["Authorization"] = f"Bearer {token}"

    def _build_url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        kwargs.setdefault("timeout", settings.TIMEOUT)
        response = self.session.request(method, self._build_url(path), **kwargs)

        # In ra de khi test fail ban nhin log la biet ngay goi cai gi, nhan lai gi.
        print(
            f"\n[{method}] {response.url} -> {response.status_code} "
            f"({response.elapsed.total_seconds():.2f}s)"
        )
        return response

    def get(self, path: str, **kwargs) -> requests.Response:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self._request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self._request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs) -> requests.Response:
        return self._request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self._request("DELETE", path, **kwargs)
