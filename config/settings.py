"""Cau hinh tap trung cho toan bo bo test.

Nguyen tac: KHONG hardcode URL / tai khoan trong file test.
Moi thu doc tu bien moi truong (.env hoac bien moi truong cua CI),
nho vay doi tu dev -> staging -> prod chi can doi 1 dong trong .env.
"""

import os

from dotenv import load_dotenv

# Doc file .env neu co. Neu khong co thi dung gia tri mac dinh ben duoi.
load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://dummyjson.com")
API_USERNAME = os.getenv("API_USERNAME", "emilys")
API_PASSWORD = os.getenv("API_PASSWORD", "emilyspass")

# Timeout tinh bang giay. Luon dat timeout cho moi request:
# khong co timeout, test treo vinh vien khi server khong tra loi.
TIMEOUT = int(os.getenv("TIMEOUT", "20"))

# Nguong thoi gian phan hoi toi da coi la chap nhan duoc (giay).
MAX_RESPONSE_TIME = float(os.getenv("MAX_RESPONSE_TIME", "5"))
