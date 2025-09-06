# utils/date_utils.py
"""
日期时间工具函数
处理日期时间相关的操作和转换
"""

from datetime import datetime, timedelta, date
from typing import Optional, Union
import re
import logging

logger = logging.getLogger(__name__)


def parse_date_string(date_str: str) -> datetime:
    """
    解析日期字符串为datetime对象
    支持多种日期格式

    Args:
        date_str: 日期字符串

    Returns:
        datetime对象

    Raises:
        ValueError: 如果日期格式无效
    """
    if not date_str:
        raise ValueError("日期字符串不能为空")

    # 尝试多种日期格式
    formats = [
        "%Y-%m-%d",  # 2023-10-15
        "%Y/%m/%d",  # 2023/10/15
        "%Y%m%d",  # 20231015
        "%Y-%m-%d %H:%M:%S",  # 2023-10-15 14:30:45
        "%Y/%m/%d %H:%M:%S",  # 2023/10/15 14:30:45
        "%Y%m%d%H%M%S",  # 20231015143045
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    # 如果所有格式都失败，尝试使用dateutil解析
    try:
        from dateutil import parser
        return parser.parse(date_str)
    except (ImportError, ValueError):
        raise ValueError(f"无法解析日期字符串: {date_str}")


def get_period_start(dt: datetime, frequency_type: str) -> datetime:
    """
    获取指定频率类型的周期开始时间

    Args:
        dt: 参考时间
        frequency_type: 频率类型 (daily, weekly, monthly, yearly)

    Returns:
        周期开始时间
    """
    if frequency_type == "daily":
        return datetime(dt.year, dt.month, dt.day)

    elif frequency_type == "weekly":
        # 周一作为一周的开始
        days_since_monday = dt.weekday()
        return datetime(dt.year, dt.month, dt.day) - timedelta(days=days_since_monday)

    elif frequency_type == "monthly":
        return datetime(dt.year, dt.month, 1)

    elif frequency_type == "yearly":
        return datetime(dt.year, 1, 1)

    else:
        # 默认返回当天开始时间
        return datetime(dt.year, dt.month, dt.day)


def get_period_end(dt: datetime, frequency_type: str) -> datetime:
    """
    获取指定频率类型的周期结束时间

    Args:
        dt: 参考时间
        frequency_type: 频率类型 (daily, weekly, monthly, yearly)

    Returns:
        周期结束时间
    """
    if frequency_type == "daily":
        return datetime(dt.year, dt.month, dt.day, 23, 59, 59)

    elif frequency_type == "weekly":
        # 周日作为一周的结束
        days_until_sunday = 6 - dt.weekday()
        end_date = dt + timedelta(days=days_until_sunday)
        return datetime(end_date.year, end_date.month, end_date.day, 23, 59, 59)

    elif frequency_type == "monthly":
        # 获取下个月的第一天，然后减去一天
        if dt.month == 12:
            next_month = datetime(dt.year + 1, 1, 1)
        else:
            next_month = datetime(dt.year, dt.month + 1, 1)

        return next_month - timedelta(seconds=1)

    elif frequency_type == "yearly":
        return datetime(dt.year, 12, 31, 23, 59, 59)

    else:
        # 默认返回当天结束时间
        return datetime(dt.year, dt.month, dt.day, 23, 59, 59)


def is_same_day(dt1: datetime, dt2: datetime) -> bool:
    """
    检查两个日期时间是否在同一天

    Args:
        dt1: 第一个日期时间
        dt2: 第二个日期时间

    Returns:
        是否在同一天
    """
    return dt1.date() == dt2.date()


def is_same_week(dt1: datetime, dt2: datetime) -> bool:
    """
    检查两个日期时间是否在同一周

    Args:
        dt1: 第一个日期时间
        dt2: 第二个日期时间

    Returns:
        是否在同一周
    """
    # 使用ISO周号和年份进行比较
    return dt1.isocalendar()[0:2] == dt2.isocalendar()[0:2]


def is_same_month(dt1: datetime, dt2: datetime) -> bool:
    """
    检查两个日期时间是否在同一月

    Args:
        dt1: 第一个日期时间
        dt2: 第二个日期时间

    Returns:
        是否在同一月
    """
    return dt1.year == dt2.year and dt1.month == dt2.month


def format_date(dt: datetime, fmt: str = "%Y-%m-%d") -> str:
    """
    格式化日期时间为字符串

    Args:
        dt: 日期时间对象
        fmt: 格式字符串

    Returns:
        格式化后的日期字符串
    """
    return dt.strftime(fmt)


def format_datetime(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化日期时间为字符串（包含时间）

    Args:
        dt: 日期时间对象
        fmt: 格式字符串

    Returns:
        格式化后的日期时间字符串
    """
    return dt.strftime(fmt)


def get_days_between(start_date: datetime, end_date: datetime) -> int:
    """
    计算两个日期之间的天数

    Args:
        start_date: 开始日期
        end_date: 结束日期

    Returns:
        天数差
    """
    return (end_date.date() - start_date.date()).days


def add_days(dt: datetime, days: int) -> datetime:
    """
    添加指定天数到日期时间

    Args:
        dt: 日期时间对象
        days: 要添加的天数

    Returns:
        新的日期时间对象
    """
    return dt + timedelta(days=days)


def get_start_of_day(dt: datetime) -> datetime:
    """
    获取某天的开始时间（00:00:00）

    Args:
        dt: 日期时间对象

    Returns:
        当天的开始时间
    """
    return datetime(dt.year, dt.month, dt.day)


def get_end_of_day(dt: datetime) -> datetime:
    """
    获取某天的结束时间（23:59:59）

    Args:
        dt: 日期时间对象

    Returns:
        当天的结束时间
    """
    return datetime(dt.year, dt.month, dt.day, 23, 59, 59)


def get_age(birth_date: datetime, reference_date: datetime = None) -> int:
    """
    计算年龄

    Args:
        birth_date: 出生日期
        reference_date: 参考日期（默认为当前日期）

    Returns:
        年龄
    """
    if reference_date is None:
        reference_date = datetime.now()

    age = reference_date.year - birth_date.year

    # 如果生日还没到，减一岁
    if (reference_date.month, reference_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    return age