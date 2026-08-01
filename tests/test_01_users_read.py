"""Test doc du lieu user: GET chi tiet, danh sach, phan trang, tim kiem.

Day la file de bat dau doc. Moi test theo cau truc 3 buoc:
    1. Chuan bi du lieu
    2. Goi API
    3. Assert ket qua
"""

import pytest
from jsonschema import validate

from config import settings


@pytest.mark.smoke
def test_lay_user_theo_id_tra_ve_200(users_api):
    response = users_api.get_user(1)

    assert response.status_code == 200
    assert response.json()["id"] == 1


@pytest.mark.smoke
def test_response_dung_cau_truc_schema(users_api, user_schema):
    """Kiem tra response dung KIEU DU LIEU va du FIELD bat buoc.

    Quan trong hon assert tung field: chi can backend doi kieu du lieu
    (vi du age tu so thanh chuoi) la test nay bat duoc ngay.
    """
    response = users_api.get_user(1)

    validate(instance=response.json(), schema=user_schema)


def test_du_lieu_user_dung_nhu_mong_doi(users_api):
    data = users_api.get_user(1).json()

    assert data["firstName"] == "Emily"
    assert data["lastName"] == "Johnson"
    assert data["email"].endswith("@x.dummyjson.com")
    assert isinstance(data["age"], int)


@pytest.mark.parametrize("user_id", [1, 2, 3, 10, 50])
def test_nhieu_user_deu_hop_le(users_api, user_schema, user_id):
    """parametrize = chay lai cung mot test voi nhieu du lieu khac nhau.

    5 dong ket qua trong report, chi 1 lan viet code.
    """
    response = users_api.get_user(user_id)

    assert response.status_code == 200
    assert response.json()["id"] == user_id
    validate(instance=response.json(), schema=user_schema)


# ------------------------------------------------------------------ Negative

@pytest.mark.negative
def test_user_khong_ton_tai_tra_ve_404(users_api):
    response = users_api.get_user(9999)

    assert response.status_code == 404
    assert "not found" in response.json()["message"].lower()


@pytest.mark.negative
@pytest.mark.parametrize(
    "user_id, mo_ta",
    [
        (9999, "id qua lon, khong ton tai"),
        ("abc", "id la chu, sai kieu du lieu"),
        (-1, "id am"),
        (0, "id bang 0"),
    ],
)
def test_id_khong_hop_le_tra_ve_loi_client(users_api, user_id, mo_ta):
    """Moi truong hop sai phai tra ve 4xx, KHONG duoc tra ve 5xx.

    5xx nghia la server crash -> day luon la bug, ke ca khi input sai.
    """
    response = users_api.get_user(user_id)

    assert 400 <= response.status_code < 500, f"{mo_ta}: nhan {response.status_code}"


# ---------------------------------------------------------- Danh sach & phan trang

def test_danh_sach_user_dung_cau_truc(users_api):
    data = users_api.list_users().json()

    assert set(["users", "total", "skip", "limit"]).issubset(data.keys())
    assert isinstance(data["users"], list)
    assert data["total"] > 0


@pytest.mark.parametrize("limit", [1, 5, 20])
def test_phan_trang_tra_dung_so_luong(users_api, limit):
    data = users_api.list_users(limit=limit).json()

    assert len(data["users"]) == limit
    assert data["limit"] == limit


def test_skip_bo_qua_dung_so_ban_ghi(users_api):
    trang_dau = users_api.list_users(limit=5, skip=0).json()["users"]
    trang_sau = users_api.list_users(limit=5, skip=5).json()["users"]

    id_trang_dau = [u["id"] for u in trang_dau]
    id_trang_sau = [u["id"] for u in trang_sau]

    # Hai trang khong duoc trung ban ghi nao
    assert set(id_trang_dau).isdisjoint(id_trang_sau)


@pytest.mark.negative
def test_skip_vuot_qua_tong_so_tra_ve_danh_sach_rong(users_api):
    data = users_api.list_users(limit=10, skip=999999).json()

    assert data["users"] == []


# ------------------------------------------------------------------ Tim kiem

def test_tim_kiem_tra_ve_ket_qua_khop(users_api):
    data = users_api.search_users("Emily").json()

    assert data["total"] > 0
    for user in data["users"]:
        ho_ten = f"{user['firstName']} {user['lastName']}".lower()
        assert "emily" in ho_ten or "emily" in user["email"].lower()


@pytest.mark.negative
def test_tim_kiem_khong_co_ket_qua(users_api):
    data = users_api.search_users("khongtontaidauca12345").json()

    assert data["total"] == 0
    assert data["users"] == []


# ---------------------------------------------------------------- Hieu nang

@pytest.mark.slow
def test_thoi_gian_phan_hoi_trong_nguong(users_api):
    response = users_api.get_user(1)

    thoi_gian = response.elapsed.total_seconds()
    assert thoi_gian < settings.MAX_RESPONSE_TIME, f"API tra loi mat {thoi_gian:.2f}s"
