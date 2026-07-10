import os
import re
from cryptography.fernet import Fernet

# 从环境变量读取加密密钥；不存在时生成一个临时密钥（仅 Demo 环境）
_ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")
if not _ENCRYPTION_KEY:
    _ENCRYPTION_KEY = Fernet.generate_key().decode()

_fernet = Fernet(_ENCRYPTION_KEY.encode())


def encrypt(value: str) -> str:
    """对敏感字段进行加密。"""
    if not value:
        return ""
    return _fernet.encrypt(value.encode()).decode()


def decrypt(token: str) -> str:
    """解密敏感字段。如果密钥不匹配或数据损坏，返回占位符避免接口 500。"""
    if not token:
        return ""
    try:
        return _fernet.decrypt(token.encode()).decode()
    except Exception:
        return "[无法解密]"


def mask_name(name: str) -> str:
    """姓名脱敏：张晓明 → 张*明；张三丰 → 张**；两个字 → *三。"""
    if not name:
        return ""
    length = len(name)
    if length == 1:
        return "*"
    if length == 2:
        return name[0] + "*"
    return name[0] + "*" * (length - 2) + name[-1]


def mask_phone(phone: str) -> str:
    """手机号脱敏：13800138000 → 138****8000。"""
    if not phone or len(phone) < 7:
        return phone
    return phone[:3] + "****" + phone[-4:]


def mask_id_card(id_card: str) -> str:
    """身份证号脱敏：只保留前 1 位和后 2 位。"""
    if not id_card or len(id_card) < 4:
        return id_card
    return id_card[0] + "*" * (len(id_card) - 3) + id_card[-2:]
