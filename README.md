# API Testing Practice — Python + pytest

Bộ khung (framework) kiểm thử API tự động, viết bằng Python. Dùng để tự học và làm portfolio.

**Trạng thái:** 47 passed · 11 xfailed · 0 failed — đã chạy thật, không phải code mẫu trên giấy.

API đích: [dummyjson.com](https://dummyjson.com) — miễn phí, không cần đăng ký, hỗ trợ cả login.

---

## Chạy thử trong 3 lệnh

```bash
pip install -r requirements.txt
```

```bash
pytest
```

```bash
pytest --html=report.html --self-contained-html
```

Lệnh thứ 3 tạo file `report.html` — mở bằng trình duyệt để xem report đầy đủ.

> **Nếu `pytest` báo "command not found"** trên Windows, dùng `python -m pytest` thay thế.

### Dùng virtual environment (khuyến nghị)

Venv giúp thư viện của project này không lẫn với project khác:

```bash
python -m venv .venv && .venv/Scripts/activate && pip install -r requirements.txt
```

Trên macOS/Linux đổi `.venv/Scripts/activate` thành `source .venv/bin/activate`.

---

## Các lệnh hay dùng

| Lệnh | Tác dụng |
|---|---|
| `pytest` | Chạy toàn bộ |
| `pytest -m smoke` | Chỉ chạy test smoke (5 test, ~2 giây) |
| `pytest -m "not slow"` | Bỏ qua test chạy lâu |
| `pytest -m negative` | Chỉ chạy test trường hợp lỗi |
| `pytest tests/test_03_auth.py` | Chạy 1 file |
| `pytest -k "dang_nhap"` | Chạy các test có tên chứa "dang_nhap" |
| `pytest -x` | Dừng ngay khi gặp fail đầu tiên |
| `pytest --lf` | Chỉ chạy lại những test đã fail lần trước |
| `pytest -s` | Hiện log request/response ra màn hình |

---

## Cấu trúc thư mục

```
api-testing-practice/
├── api/                    # Tầng gọi API — không assert ở đây
│   ├── base_client.py      # Lớp nền: ghép URL, gắn header, timeout, log
│   ├── users_api.py        # Các endpoint /users
│   └── auth_api.py         # Đăng nhập, /auth/me
├── config/
│   └── settings.py         # Đọc cấu hình từ .env — không hardcode URL
├── schemas/
│   └── user_schema.json    # JSON Schema để validate cấu trúc response
├── tests/                  # Tầng test — chỉ assert ở đây
│   ├── test_01_users_read.py    # GET, phân trang, tìm kiếm
│   ├── test_02_users_crud.py    # Tạo / sửa / xoá
│   ├── test_03_auth.py          # Đăng nhập, phân quyền
│   └── test_04_validation.py    # Validation & bảo mật đầu vào
├── conftest.py             # Fixture dùng chung
├── pytest.ini              # Cấu hình pytest, khai báo marker
├── .env.example            # Mẫu cấu hình — copy thành .env
└── .github/workflows/      # CI chạy tự động trên GitHub
```

### Nguyên tắc thiết kế quan trọng nhất

**Tách tầng gọi API và tầng assert.**

File test không bao giờ gọi `requests` trực tiếp. Nó gọi hàm nghiệp vụ như `users_api.get_user(1)`.

Lợi ích: khi API đổi (thêm header bắt buộc, đổi path), bạn sửa **một chỗ** trong `api/`, thay vì sửa 200 file test.

---

## Đọc theo thứ tự nào

1. `tests/test_01_users_read.py` — dễ nhất, thấy ngay cấu trúc 1 test
2. `api/users_api.py` → `api/base_client.py` — hiểu request được gửi thế nào
3. `conftest.py` — hiểu fixture
4. `tests/test_04_validation.py` — phần dạy tư duy test nhiều nhất

---

## Vì sao có test XFAIL?

`XFAIL` = *expected to fail*, test được đánh dấu "biết trước là sẽ trượt".

dummyjson là **mock API**: gửi `age = "không-phải-số"` nó vẫn trả `201 Created` thay vì `400 Bad Request`. Các test validation vì thế không thể pass được.

Nhưng ta **không hạ thấp assert cho vừa đủ pass**. Test phải thể hiện đúng kỳ vọng nghiệp vụ:

- Chạy trên API thật có validation → test tự động chuyển thành **XPASS**, bạn biết ngay
- Viết `assert status_code in (200, 201, 400)` cho "an toàn" là thói quen xấu nhất của QA automation — test kiểu đó không bao giờ bắt được bug

Đây cũng là điều nên nói khi phỏng vấn.

---

## Hai bug thật đã phát hiện khi dựng repo này

Ghi lại vì đây là loại lỗi bạn sẽ gặp trong công việc thật:

**1. Test phân quyền pass sai do cookie sót lại**

`requests.Session` tự lưu cookie. Sau khi login, dummyjson trả cookie `accessToken`, nên session đó vẫn "đang đăng nhập" ở request sau — dù không hề gắn header `Authorization`.

Hệ quả: test "gọi API không có token phải bị chặn" nhận `200` và **pass sai**.

Cách sửa: test phân quyền bắt buộc dùng client sạch → fixture `fresh_auth_api` trong `conftest.py`.

> Bài học: test bảo mật pass không có nghĩa là hệ thống an toàn. Phải kiểm tra xem nó pass **vì lý do đúng** hay không.

**2. Test chuỗi CRUD trượt vì mock không lưu dữ liệu**

`POST /users/add` trả `201` với `id: 209`, nhưng `PUT /users/209` ngay sau đó trả `404` — mock không lưu thật. Test được đánh dấu `xfail` kèm giải thích, và giữ nguyên cấu trúc chaining chuẩn để dùng lại trên API thật.

---

## CI/CD

File [.github/workflows/api-tests.yml](.github/workflows/api-tests.yml) chạy toàn bộ test tự động khi:

- Push code lên nhánh `main`
- Tạo pull request
- 08:00 giờ VN hằng ngày (nightly)
- Bấm nút chạy tay trên tab **Actions** của GitHub

Report được lưu thành artifact, tải về được kể cả khi test fail.

### Đưa lên GitHub

```bash
git init && git add . && git commit -m "Bo test API dau tien"
```

Sau đó tạo repo rỗng trên GitHub và chạy lệnh `git remote add` + `git push` mà GitHub hiển thị.

> ⚠️ Kiểm tra `git status` trước khi commit: file `.env` **phải không** xuất hiện. Nó đã nằm trong `.gitignore`, nhưng luôn nhìn lại một lần.

---

## Bảo mật

- Mật khẩu, token **không bao giờ** viết thẳng vào code — để trong `.env` (đã gitignore)
- Trên CI, dùng **GitHub Secrets**: `Settings → Secrets and variables → Actions`
- Tài khoản `emilys / emilyspass` trong repo này là tài khoản demo công khai của dummyjson, không phải dữ liệu thật
- Không commit URL nội bộ công ty, dữ liệu khách hàng, hay token môi trường staging/prod

---

## Bài tập tự làm tiếp

Xem phần **Giai đoạn 4** trong [roadmap-api-testing.md](../roadmap-api-testing.md) — có 10 bài tập tăng dần độ khó, làm trên chính repo này.
