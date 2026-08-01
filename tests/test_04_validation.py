"""Test validation du lieu dau vao khi tao user.

DOC KY PHAN NAY — day la bai hoc quan trong nhat cua ca repo.

Cac test duoi day duoc danh dau `xfail` (expected to fail = du kien that bai).
Ly do: dummyjson la MOCK API, no nhan moi thu ban gui len va luon tra ve 201,
khong he validate gi ca.

Tren mot API that, gui `age = "khong-phai-so"` PHAI nhan ve 400 Bad Request.
Neu API that cua ban tra ve 201 nhu the nay thi do chinh la BUG can bao cao.

Vi sao van viet test biet truoc la fail, thay vi xoa di?
    - Test the hien DUNG ky vong nghiep vu, khong phai chieu theo bug hien tai
    - Khi dev sua xong, test tu chuyen thanh XPASS -> ban biet ngay
    - Viet assert de dai cho "vua du pass" la thoi quen xau nhat cua QA automation

Chay rieng nhom nay:  pytest tests/test_04_validation.py -v
"""

import pytest

LY_DO_MOCK = "dummyjson la mock API nen khong validate input. API that phai tra ve 400."


@pytest.mark.negative
@pytest.mark.xfail(reason=LY_DO_MOCK, strict=False)
@pytest.mark.parametrize(
    "payload, mo_ta",
    [
        ({}, "payload rong hoan toan"),
        ({"lastName": "Hoang"}, "thieu firstName (field bat buoc)"),
        ({"firstName": "", "lastName": "Hoang"}, "firstName la chuoi rong"),
        ({"firstName": "A" * 500, "lastName": "Hoang"}, "firstName qua dai (500 ky tu)"),
        ({"firstName": "Hien", "age": "khong-phai-so"}, "age sai kieu du lieu"),
        ({"firstName": "Hien", "age": -5}, "age am"),
        ({"firstName": "Hien", "age": 999}, "age vuot nguong hop ly"),
        ({"firstName": "Hien", "email": "email-sai-dinh-dang"}, "email khong dung dinh dang"),
        ({"firstName": "<script>alert(1)</script>"}, "thu chen ma XSS"),
        ({"firstName": "Hien", "id": 1}, "co tinh gan id (mass assignment)"),
    ],
)
def test_du_lieu_khong_hop_le_phai_bi_tu_choi(users_api, payload, mo_ta):
    response = users_api.create_user(payload)

    assert response.status_code == 400, f"{mo_ta}: mong doi 400, nhan {response.status_code}"


# --------------------------------------------------------------------------
# Cac test duoi day KHONG xfail — chung phai pass tren moi API,
# ke ca API mock. Server khong duoc phep crash du input xau den dau.
# --------------------------------------------------------------------------

@pytest.mark.negative
@pytest.mark.parametrize(
    "payload, mo_ta",
    [
        ({}, "payload rong"),
        ({"firstName": "A" * 5000}, "chuoi cuc dai"),
        ({"firstName": "Nguyen Van Tam"}, "tieng Viet co dau"),
        ({"firstName": "日本語テスト"}, "ky tu Unicode"),
        ({"firstName": "Robert'); DROP TABLE users;--"}, "thu SQL injection"),
        ({"firstName": None}, "gia tri null"),
    ],
)
def test_server_khong_duoc_crash_voi_input_xau(users_api, payload, mo_ta):
    """Bat ky input nao cung khong duoc lam server tra ve 5xx.

    4xx = server tu choi mot cach co kiem soat  -> chap nhan duoc
    5xx = server vo tay, chua xu ly ngoai le    -> luon la BUG
    """
    response = users_api.create_user(payload)

    assert response.status_code < 500, f"{mo_ta}: server tra ve {response.status_code}"


@pytest.mark.negative
def test_tieng_viet_co_dau_khong_bi_loi_font(users_api):
    """Bug kinh dien o VN: du lieu tieng Viet luu xong bi thanh 'Nguy?n V?n'."""
    payload = {"firstName": "Nguyễn", "lastName": "Hoàng Điệp"}

    data = users_api.create_user(payload).json()

    assert data["firstName"] == "Nguyễn"
    assert data["lastName"] == "Hoàng Điệp"
