# tests/test_utils.py
"""
工具函数测试
测试各种工具函数的功能
"""

import pytest
from datetime import datetime, timedelta


def test_date_utils():
    """
    测试日期工具函数
    """
    from app.utils.date_utils import (
        parse_date_string, get_period_start, get_period_end,
        is_same_day, is_same_week, is_same_month,
        format_date, format_datetime
    )

    # 测试日期解析
    test_date = "2023-10-15"
    parsed_date = parse_date_string(test_date)
    assert parsed_date.year == 2023
    assert parsed_date.month == 10
    assert parsed_date.day == 15

    # 测试周期开始时间
    test_datetime = datetime(2023, 10, 15, 14, 30, 45)

    daily_start = get_period_start(test_datetime, "daily")
    assert daily_start == datetime(2023, 10, 15)

    weekly_start = get_period_start(test_datetime, "weekly")
    assert weekly_start.weekday() == 0  # 周一

    monthly_start = get_period_start(test_datetime, "monthly")
    assert monthly_start == datetime(2023, 10, 1)

    yearly_start = get_period_start(test_datetime, "yearly")
    assert yearly_start == datetime(2023, 1, 1)

    # 测试周期结束时间
    daily_end = get_period_end(test_datetime, "daily")
    assert daily_end == datetime(2023, 10, 15, 23, 59, 59)

    # 测试日期比较
    date1 = datetime(2023, 10, 15, 10, 30, 0)
    date2 = datetime(2023, 10, 15, 20, 45, 0)
    date3 = datetime(2023, 10, 16, 8, 0, 0)

    assert is_same_day(date1, date2) is True
    assert is_same_day(date1, date3) is False

    # 测试日期格式化
    formatted_date = format_date(test_datetime)
    assert formatted_date == "2023-10-15"

    formatted_datetime = format_datetime(test_datetime)
    assert formatted_datetime == "2023-10-15 14:30:45"


def test_frequency_utils():
    """
    测试频率工具函数
    """
    from app.utils.frequency_utils import (
        can_complete_task, get_max_completions,
        validate_frequency_config, get_next_available_time
    )

    # 测试每日频率
    daily_config = {
        "frequency_type": "daily",
        "frequency_config": {"times_per_day": 2}
    }

    assert can_complete_task(daily_config) is True
    assert get_max_completions(daily_config) == 2
    assert validate_frequency_config("daily", {"times_per_day": 2}) is True

    # 测试每周频率
    weekly_config = {
        "frequency_type": "weekly",
        "frequency_config": {"times_per_week": 3, "days_of_week": [0, 3, 6]}
    }

    # 检查当前日期是否在允许的星期几
    current_weekday = datetime.now().weekday()
    expected_result = current_weekday in [0, 3, 6]
    assert can_complete_task(weekly_config) == expected_result

    assert get_max_completions(weekly_config) == 3
    assert validate_frequency_config("weekly", {"times_per_week": 3, "days_of_week": [0, 3, 6]}) is True

    # 测试无效配置
    assert validate_frequency_config("daily", {"times_per_day": -1}) is False
    assert validate_frequency_config("weekly", {"times_per_week": 0, "days_of_week": [7]}) is False

    # 测试下一个可用时间
    next_time = get_next_available_time(daily_config)
    assert next_time is not None
    assert next_time > datetime.now()


def test_security_utils():
    """
    测试安全工具函数
    """
    from app.utils.security_utils import (
        encrypt_data, decrypt_data, generate_random_string,
        hash_password, verify_password, validate_password_strength
    )

    # 测试加密解密
    original_data = "敏感数据"
    encrypted_data = encrypt_data(original_data)
    decrypted_data = decrypt_data(encrypted_data)

    assert decrypted_data == original_data
    assert encrypted_data != original_data

    # 测试随机字符串生成
    random_str = generate_random_string(16)
    assert len(random_str) == 16
    assert random_str != generate_random_string(16)  # 两次生成应该不同

    # 测试密码哈希和验证
    password = "my_secure_password"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True
    assert verify_password("wrong_password", hashed_password) is False

    # 测试密码强度验证
    weak_password = "123456"
    strong_password = "SecureP@ssw0rd123"

    weak_result = validate_password_strength(weak_password)
    strong_result = validate_password_strength(strong_password)

    assert weak_result["valid"] is False
    assert strong_result["valid"] is True
    assert strong_result["strength"] == "强"


def test_cache_utils():
    """
    测试缓存工具函数
    """
    from app.utils.cache_utils import CacheManager

    cache = CacheManager()

    # 测试设置和获取缓存
    test_key = "test_key"
    test_value = {"name": "测试值", "count": 42}

    assert cache.set(test_key, test_value) is True
    assert cache.get(test_key) == test_value

    # 测试缓存不存在的情况
    assert cache.get("non_existent_key") is None
    assert cache.get("non_existent_key", "default") == "default"

    # 测试缓存存在性检查
    assert cache.exists(test_key) is True
    assert cache.exists("non_existent_key") is False

    # 测试缓存删除
    assert cache.delete(test_key) is True
    assert cache.get(test_key) is None

    # 测试哈希表操作
    hash_key = "test_hash"
    field1 = "field1"
    value1 = "value1"
    field2 = "field2"
    value2 = {"nested": "value"}

    assert cache.hset(hash_key, field1, value1) is True
    assert cache.hset(hash_key, field2, value2) is True

    assert cache.hget(hash_key, field1) == value1
    assert cache.hget(hash_key, field2) == value2
    assert cache.hget(hash_key, "non_existent_field") is None

    assert cache.hdel(hash_key, field1) is True
    assert cache.hget(hash_key, field1) is None


def test_validation_utils():
    """
    测试验证工具函数
    """
    from app.utils.validation_utils import (
        validate_email, validate_phone, validate_url,
        validate_date_string, validate_integer, validate_string
    )

    # 测试邮箱验证
    assert validate_email("test@example.com") is True
    assert validate_email("invalid_email") is False
    assert validate_email("test@.com") is False

    # 测试手机号验证
    assert validate_phone("13800138000") is True
    assert validate_phone("12345678901") is False
    assert validate_phone("abcdefghijk") is False

    # 测试URL验证
    assert validate_url("https://example.com") is True
    assert validate_url("ftp://example.com/file.txt") is True
    assert validate_url("invalid_url") is False

    # 测试日期验证
    assert validate_date_string("2023-10-15") is True
    assert validate_date_string("2023/10/15") is True
    assert validate_date_string("2023-13-45") is False

    # 测试整数验证
    assert validate_integer("42", min_value=0, max_value=100) is True
    assert validate_integer("150", min_value=0, max_value=100) is False
    assert validate_integer("not_a_number") is False

    # 测试字符串验证
    assert validate_string("hello", min_length=3, max_length=10) is True
    assert validate_string("hi", min_length=3, max_length=10) is False
    assert validate_string("very_long_string", min_length=3, max_length=10) is False