"""Test tao / sua / xoa user (Create - Update - Delete).

LUU Y ve API dung de luyen tap:
dummyjson.com la MOCK API — no tra ve response dung chuan REST nhung
KHONG luu that vao database. Vi vay khong the "tao xong roi GET lai de kiem tra".
Tren API that cua cong ty ban, buoc GET lai de xac nhan la BAT BUOC —
xem ham test_luong_crud_day_du ben duoi de biet cach viet.
"""

import pytest


@pytest.mark.crud
@pytest.mark.smoke
def test_tao_user_tra_ve_201(users_api, new_user_payload):
    response = users_api.create_user(new_user_payload)

    assert response.status_code == 201


@pytest.mark.crud
def test_tao_user_tra_dung_du_lieu_da_gui(users_api, new_user_payload):
    """Response phai phan anh dung nhung gi minh gui len."""
    data = users_api.create_user(new_user_payload).json()

    for field, gia_tri in new_user_payload.items():
        assert data[field] == gia_tri, f"Field '{field}' khong khop"


@pytest.mark.crud
def test_tao_user_duoc_cap_id_moi(users_api, new_user_payload):
    data = users_api.create_user(new_user_payload).json()

    assert "id" in data
    assert isinstance(data["id"], int)
    assert data["id"] > 0


@pytest.mark.crud
def test_cap_nhat_user(users_api):
    response = users_api.update_user(1, {"lastName": "DaCapNhat"})

    assert response.status_code == 200
    data = response.json()
    assert data["lastName"] == "DaCapNhat"
    # Field khong gui len phai giu nguyen gia tri cu
    assert data["firstName"] == "Emily"
    assert data["id"] == 1


@pytest.mark.crud
def test_xoa_user(users_api):
    response = users_api.delete_user(1)

    assert response.status_code == 200
    data = response.json()
    assert data["isDeleted"] is True
    assert data["id"] == 1
    assert data["deletedOn"], "Phai co thoi diem xoa"


@pytest.mark.crud
@pytest.mark.negative
def test_xoa_user_khong_ton_tai(users_api):
    response = users_api.delete_user(9999)

    assert 400 <= response.status_code < 500


@pytest.mark.crud
@pytest.mark.slow
@pytest.mark.xfail(
    reason="dummyjson khong luu that: user vua tao (id 209) khong ton tai o request sau "
           "nen PUT tra ve 404. Tren API that, luong nay phai pass.",
    strict=False,
)
def test_luong_crud_day_du(users_api, new_user_payload):
    """Test tich hop: chay lien tiep nhieu API theo dung nghiep vu thuc te.

    Day la MAU CHUAN ban se dung tren API that cua cong ty:
    lay id tu buoc truoc lam dau vao cho buoc sau (chaining).

    Voi API that, sau moi buoc ban nen GET lai de xac nhan du lieu
    da thuc su thay doi trong DB, va nho xoa du lieu rac sau khi test xong.
    """
    # 1. TAO
    tao = users_api.create_user(new_user_payload)
    assert tao.status_code == 201
    user_id = tao.json()["id"]

    # 2. SUA
    sua = users_api.update_user(user_id, {"age": 30})
    assert sua.status_code == 200
    assert sua.json()["age"] == 30

    # 3. XOA
    xoa = users_api.delete_user(user_id)
    assert xoa.status_code == 200
    assert xoa.json()["isDeleted"] is True
