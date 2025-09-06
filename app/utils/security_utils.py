# utils/security_utils.py
"""
安全工具函数
处理加密、解密和密码相关的操作
"""

import hashlib
import hmac
import base64
import secrets
import string
from typing import Optional
import logging

from passlib.context import CryptContext
from cryptography.fernet import Fernet

from app.core.config import settings

logger = logging.getLogger(__name__)

# 密码哈希上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 加密密钥（从配置中获取或生成）
try:
    cipher_suite = Fernet(settings.SECRET_KEY.encode())
except Exception:
    # 如果SECRET_KEY不适合作为Fernet密钥，生成一个新的
    cipher_suite = Fernet(Fernet.generate_key())


def encrypt_data(data: str) -> str:
    """
    加密数据

    Args:
        data: 要加密的数据字符串

    Returns:
        加密后的字符串（Base64编码）
    """
    try:
        encrypted_data = cipher_suite.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted_data).decode()
    except Exception as e:
        logger.error(f"加密数据失败: {str(e)}")
        raise


def decrypt_data(encrypted_data: str) -> str:
    """
    解密数据

    Args:
        encrypted_data: 加密后的字符串（Base64编码）

    Returns:
        解密后的原始字符串
    """
    try:
        encrypted_data = base64.urlsafe_b64decode(encrypted_data.encode())
        decrypted_data = cipher_suite.decrypt(encrypted_data)
        return decrypted_data.decode()
    except Exception as e:
        logger.error(f"解密数据失败: {str(e)}")
        raise


def generate_random_string(length: int = 32) -> str:
    """
    生成随机字符串

    Args:
        length: 字符串长度

    Returns:
        随机字符串
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def hash_password(password: str) -> str:
    """
    哈希密码

    Args:
        password: 明文密码

    Returns:
        哈希后的密码
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码

    Args:
        plain_password: 明文密码
        hashed_password: 哈希后的密码

    Returns:
        密码是否匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


def generate_hmac_signature(data: str, key: str) -> str:
    """
    生成HMAC签名

    Args:
        data: 要签名的数据
        key: 密钥

    Returns:
        HMAC签名（Base64编码）
    """
    signature = hmac.new(
        key.encode(),
        data.encode(),
        hashlib.sha256
    ).digest()

    return base64.b64encode(signature).decode()


def verify_hmac_signature(data: str, signature: str, key: str) -> bool:
    """
    验证HMAC签名

    Args:
        data: 原始数据
        signature: 要验证的签名（Base64编码）
        key: 密钥

    Returns:
        签名是否有效
    """
    expected_signature = generate_hmac_signature(data, key)
    return hmac.compare_digest(expected_signature, signature)


def generate_api_key() -> str:
    """
    生成API密钥

    Returns:
        API密钥
    """
    return generate_random_string(32)


def generate_csrf_token() -> str:
    """
    生成CSRF令牌

    Returns:
        CSRF令牌
    """
    return generate_random_string(32)


def sanitize_input(input_str: str) -> str:
    """
    清理用户输入，防止XSS攻击

    Args:
        input_str: 用户输入的字符串

    Returns:
        清理后的字符串
    """
    if not input_str:
        return ""

    # 替换HTML特殊字符
    sanitized = input_str.replace('&', '&amp;')
    sanitized = sanitized.replace('<', '&lt;')
    sanitized = sanitized.replace('>', '&gt;')
    sanitized = sanitized.replace('"', '&quot;')
    sanitized = sanitized.replace("'", '&#x27;')
    sanitized = sanitized.replace('/', '&#x2F;')

    return sanitized


def validate_password_strength(password: str) -> dict:
    """
    验证密码强度

    Args:
        password: 密码字符串

    Returns:
        包含验证结果的字典
    """
    result = {
        "valid": True,
        "errors": [],
        "score": 0,
        "strength": "弱"
    }

    # 检查长度
    if len(password) < 8:
        result["valid"] = False
        result["errors"].append("密码长度至少8个字符")
    else:
        result["score"] += 1

    # 检查是否包含数字
    if not any(char.isdigit() for char in password):
        result["valid"] = False
        result["errors"].append("密码必须包含至少一个数字")
    else:
        result["score"] += 1

    # 检查是否包含大写字母
    if not any(char.isupper() for char in password):
        result["valid"] = False
        result["errors"].append("密码必须包含至少一个大写字母")
    else:
        result["score"] += 1

    # 检查是否包含小写字母
    if not any(char.islower() for char in password):
        result["valid"] = False
        result["errors"].append("密码必须包含至少一个小写字母")
    else:
        result["score"] += 1

    # 检查是否包含特殊字符
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?/"
    if not any(char in special_chars for char in password):
        result["valid"] = False
        result["errors"].append("密码必须包含至少一个特殊字符")
    else:
        result["score"] += 1

    # 根据分数确定强度
    if result["score"] >= 4:
        result["strength"] = "强"
    elif result["score"] >= 3:
        result["strength"] = "中"
    else:
        result["strength"] = "弱"

    return result


def generate_password_reset_token() -> str:
    """
    生成密码重置令牌

    Returns:
        密码重置令牌
    """
    return secrets.token_urlsafe(32)


def generate_email_verification_token() -> str:
    """
    生成邮箱验证令牌

    Returns:
        邮箱验证令牌
    """
    return secrets.token_urlsafe(24)


def generate_secure_filename(original_filename: str) -> str:
    """
    生成安全的文件名

    Args:
        original_filename: 原始文件名

    Returns:
        安全的文件名
    """
    # 移除路径信息
    filename = original_filename.split('/')[-1].split('\\')[-1]

    # 生成随机前缀
    random_prefix = secrets.token_hex(8)

    # 移除特殊字符
    safe_filename = re.sub(r'[^\w\.-]', '_', filename)

    return f"{random_prefix}_{safe_filename}"


def mask_sensitive_data(data: str, visible_chars: int = 4) -> str:
    """
    掩码敏感数据

    Args:
        data: 敏感数据
        visible_chars: 可见字符数量

    Returns:
        掩码后的数据
    """
    if not data or len(data) <= visible_chars:
        return data

    masked_part = '*' * (len(data) - visible_chars)
    visible_part = data[-visible_chars:]

    return masked_part + visible_part


def generate_otp_code(length: int = 6) -> str:
    """
    生成OTP验证码

    Args:
        length: 验证码长度

    Returns:
        OTP验证码
    """
    if length < 4 or length > 8:
        length = 6

    digits = string.digits
    return ''.join(secrets.choice(digits) for _ in range(length))


def validate_otp_code(code: str, expected_code: str, expiration_time: int = 300) -> bool:
    """
    验证OTP验证码

    Args:
        code: 输入的验证码
        expected_code: 期望的验证码
        expiration_time: 过期时间（秒）

    Returns:
        验证码是否有效
    """
    # 这里简化实现，实际应用中应该检查时间戳和哈希值
    return code == expected_code


def create_password_hash_with_salt(password: str) -> dict:
    """
    创建带盐值的密码哈希

    Args:
        password: 明文密码

    Returns:
        包含哈希值和盐值的字典
    """
    salt = secrets.token_hex(16)
    salted_password = password + salt
    hashed_password = hash_password(salted_password)

    return {
        "hash": hashed_password,
        "salt": salt
    }


def verify_password_with_salt(password: str, salt: str, hashed_password: str) -> bool:
    """
    使用盐值验证密码

    Args:
        password: 明文密码
        salt: 盐值
        hashed_password: 哈希后的密码

    Returns:
        密码是否匹配
    """
    salted_password = password + salt
    return verify_password(salted_password, hashed_password)


def generate_session_id() -> str:
    """
    生成会话ID

    Returns:
        会话ID
    """
    return secrets.token_urlsafe(32)


def generate_secure_random_number(min_value: int, max_value: int) -> int:
    """
    生成安全的随机数

    Args:
        min_value: 最小值
        max_value: 最大值

    Returns:
        随机数
    """
    return secrets.randbelow(max_value - min_value + 1) + min_value


def create_data_signature(data: str, secret_key: str) -> str:
    """
    创建数据签名

    Args:
        data: 要签名的数据
        secret_key: 密钥

    Returns:
        数据签名
    """
    # 使用HMAC-SHA256创建签名
    signature = hmac.new(
        secret_key.encode(),
        data.encode(),
        hashlib.sha256
    ).digest()

    # 返回Base64编码的签名
    return base64.b64encode(signature).decode()


def verify_data_signature(data: str, signature: str, secret_key: str) -> bool:
    """
    验证数据签名

    Args:
        data: 原始数据
        signature: 要验证的签名
        secret_key: 密钥

    Returns:
        签名是否有效
    """
    expected_signature = create_data_signature(data, secret_key)
    return hmac.compare_digest(expected_signature, signature)


def generate_key_pair() -> dict:
    """
    生成RSA密钥对

    Returns:
        包含公钥和私钥的字典
    """
    try:
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import rsa

        # 生成私钥
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )

        # 获取公钥
        public_key = private_key.public_key()

        # 序列化私钥
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )

        # 序列化公钥
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        return {
            "private_key": private_pem.decode(),
            "public_key": public_pem.decode()
        }

    except ImportError:
        logger.error("cryptography库未安装，无法生成RSA密钥对")
        return {}
    except Exception as e:
        logger.error(f"生成RSA密钥对失败: {str(e)}")
        return {}