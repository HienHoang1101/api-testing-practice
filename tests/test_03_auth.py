"""Test dang nhap va phan quyen.

Day la nhom test tim ra nhieu bug nghiem trong nhat trong thuc te:
loi authentication/authorization thuong khong lam app crash,
nen QA test tay rat de bo sot.
"""

import pytest

from config import settings


@pytest.mark.auth
@pytest.mark.smoke
def test_dang_nhap_thanh_cong_tra_ve_token(auth_api):
    response = auth_api.login(settings.API_USERNAME, settings.API_PASSWORD)

    assert response.status_code == 200
    data = response.json()
    assert data["accessToken"]
    assert data["refreshToken"]
    assert data["username"] == settings.API_USERNAME


@pytest.mark.auth
def test_token_dung_dinh_dang_jwt(access_token):
    """JWT luon gom 3 phan ngan cach boi dau cham: header.payload.signature"""
    assert access_token.count(".") == 2


@pytest.mark.auth
def test_khong_tra_ve_mat_khau_trong_response(auth_api):
    """Response dang nhap tuyet doi khong duoc chua mat khau.

    Loi 'Excessive Data Exposure' — nam trong OWASP API Security Top 10.
    """
    data = auth_api.login(settings.API_USERNAME, settings.API_PASSWORD).json()

    assert "password" not in data


@pytest.mark.auth
@pytest.mark.smoke
def test_lay_thong_tin_user_hien_tai_bang_token(authed_api):
    response = authed_api.get_current_user()

    assert response.status_code == 200
    assert response.json()["username"] == settings.API_USERNAME


# ------------------------------------------------------------------ Negative

@pytest.mark.auth
@pytest.mark.negative
def test_khong_gui_token_bi_tu_choi(fresh_auth_api):
    """Phai dung `fresh_auth_api` — client chua tung dang nhap.

    Neu dung client dung chung (`auth_api`), test nay se PASS SAI:
    cookie con sot lai tu lan dang nhap truoc khien server van cho qua.
    Xem giai thich day du trong conftest.py.
    """
    response = fresh_auth_api.get_current_user()

    assert response.status_code == 401
    assert "token" in response.json()["message"].lower()


@pytest.mark.auth
@pytest.mark.negative
def test_token_sai_bi_tu_choi(fresh_auth_api):
    fresh_auth_api.set_token("day.la.token.bay.bien")

    response = fresh_auth_api.get_current_user()

    assert response.status_code == 401


@pytest.mark.auth
@pytest.mark.negative
@pytest.mark.parametrize(
    "username, password, mo_ta",
    [
        ("emilys", "sai_mat_khau", "dung user, sai mat khau"),
        ("user_khong_ton_tai", "emilyspass", "user khong ton tai"),
        ("", "", "de trong ca hai"),
        ("emilys", "", "thieu mat khau"),
        ("' OR '1'='1", "' OR '1'='1", "thu SQL injection"),
    ],
)
def test_dang_nhap_that_bai(auth_api, username, password, mo_ta):
    response = auth_api.login(username, password)

    assert response.status_code >= 400, f"{mo_ta}: dang nhap KHONG duoc phep thanh cong"
    assert "accessToken" not in response.json()


@pytest.mark.auth
@pytest.mark.negative
def test_thong_bao_loi_khong_tiet_lo_thong_tin(auth_api):
    """Message loi khong duoc noi ro 'sai mat khau' hay 'user khong ton tai'.

    Neu phan biet duoc, ke tan cong co the do xem email nao da dang ky
    (user enumeration).
    """
    sai_pass = auth_api.login("emilys", "sai_mat_khau").json()["message"]
    khong_co_user = auth_api.login("nguoi_la_hoac_khong", "batky").json()["message"]

    assert sai_pass == khong_co_user, "Message loi khac nhau -> lo thong tin user nao ton tai"
