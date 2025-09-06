# utils/validation_utils.py
"""
数据验证工具函数
提供各种数据验证功能
"""

import re
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def validate_email(email: str) -> bool:
    """
    验证邮箱地址格式

    Args:
        email: 邮箱地址

    Returns:
        是否有效
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """
    验证手机号格式（中国手机号）

    Args:
        phone: 手机号

    Returns:
        是否有效
    """
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone))


def validate_url(url: str) -> bool:
    """
    验证URL格式

    Args:
        url: URL地址

    Returns:
        是否有效
    """
    pattern = r'^(https?|ftp)://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def validate_date_string(date_str: str, fmt: str = "%Y-%m-%d") -> bool:
    """
    验证日期字符串格式

    Args:
        date_str: 日期字符串
        fmt: 日期格式

    Returns:
        是否有效
    """
    try:
        datetime.strptime(date_str, fmt)
        return True
    except ValueError:
        return False


def validate_datetime_string(datetime_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> bool:
    """
    验证日期时间字符串格式

    Args:
        datetime_str: 日期时间字符串
        fmt: 日期时间格式

    Returns:
        是否有效
    """
    try:
        datetime.strptime(datetime_str, fmt)
        return True
    except ValueError:
        return False


def validate_integer(value: Any, min_value: Optional[int] = None, max_value: Optional[int] = None) -> bool:
    """
    验证整数值

    Args:
        value: 要验证的值
        min_value: 最小值
        max_value: 最大值

    Returns:
        是否有效
    """
    try:
        int_value = int(value)
        if min_value is not None and int_value < min_value:
            return False
        if max_value is not None and int_value > max_value:
            return False
        return True
    except (ValueError, TypeError):
        return False


def validate_float(value: Any, min_value: Optional[float] = None, max_value: Optional[float] = None) -> bool:
    """
    验证浮点数值

    Args:
        value: 要验证的值
        min_value: 最小值
        max_value: 最大值

    Returns:
        是否有效
    """
    try:
        float_value = float(value)
        if min_value is not None and float_value < min_value:
            return False
        if max_value is not None and float_value > max_value:
            return False
        return True
    except (ValueError, TypeError):
        return False


def validate_string(value: Any, min_length: Optional[int] = None, max_length: Optional[int] = None) -> bool:
    """
    验证字符串值

    Args:
        value: 要验证的值
        min_length: 最小长度
        max_length: 最大长度

    Returns:
        是否有效
    """
    if not isinstance(value, str):
        return False

    if min_length is not None and len(value) < min_length:
        return False

    if max_length is not None and len(value) > max_length:
        return False

    return True


def validate_enum(value: Any, allowed_values: List[Any]) -> bool:
    """
    验证枚举值

    Args:
        value: 要验证的值
        allowed_values: 允许的值列表

    Returns:
        是否有效
    """
    return value in allowed_values


def validate_json_string(json_str: str) -> bool:
    """
    验证JSON字符串格式

    Args:
        json_str: JSON字符串

    Returns:
        是否有效
    """
    try:
        import json
        json.loads(json_str)
        return True
    except (ValueError, TypeError):
        return False


def validate_chinese_chars(text: str) -> bool:
    """
    验证中文字符

    Args:
        text: 文本内容

    Returns:
        是否只包含中文字符
    """
    pattern = r'^[\u4e00-\u9fff]+$'
    return bool(re.match(pattern, text))


def validate_alphanumeric(text: str, allow_chinese: bool = False) -> bool:
    """
    验证字母数字字符

    Args:
        text: 文本内容
        allow_chinese: 是否允许中文字符

    Returns:
        是否只包含字母数字字符
    """
    if allow_chinese:
        pattern = r'^[a-zA-Z0-9\u4e00-\u9fff]+$'
    else:
        pattern = r'^[a-zA-Z0-9]+$'

    return bool(re.match(pattern, text))


def validate_password_strength(password: str) -> Dict[str, Any]:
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


def validate_credit_card(card_number: str) -> bool:
    """
    验证信用卡号格式（使用Luhn算法）

    Args:
        card_number: 信用卡号

    Returns:
        是否有效
    """
    # 移除空格和连字符
    card_number = card_number.replace(" ", "").replace("-", "")

    # 检查是否只包含数字
    if not card_number.isdigit():
        return False

    # 使用Luhn算法验证
    def luhn_check(card_num):
        total = 0
        reverse_digits = card_num[::-1]
        for i, digit in enumerate(reverse_digits):
            n = int(digit)
            if i % 2 == 1:
                n *= 2
                if n > 9:
                    n -= 9
            total += n
        return total % 10 == 0

    return luhn_check(card_number)


def validate_id_card(id_card: str) -> bool:
    """
    验证身份证号码格式（中国身份证）

    Args:
        id_card: 身份证号码

    Returns:
        是否有效
    """
    # 移除空格
    id_card = id_card.replace(" ", "")

    # 检查长度
    if len(id_card) not in [15, 18]:
        return False

    # 检查前17位是否都是数字
    if not id_card[:17].isdigit():
        return False

    # 如果是18位身份证，检查校验码
    if len(id_card) == 18:
        # 校验码计算
        factors = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check_codes = "10X98765432"

        total = 0
        for i in range(17):
            total += int(id_card[i]) * factors[i]

        check_code = check_codes[total % 11]
        if id_card[17].upper() != check_code:
            return False

    return True