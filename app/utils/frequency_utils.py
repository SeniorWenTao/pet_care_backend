# utils/frequency_utils.py
"""
频率配置工具函数
处理任务频率相关的验证和计算
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import croniter
import logging

from models import FrequencyType

logger = logging.getLogger(__name__)


def can_complete_task(task_config: Dict[str, Any], current_time: datetime = None) -> bool:
    """
    检查当前时间是否可以完成任务

    Args:
        task_config: 任务配置
        current_time: 当前时间（默认为当前时间）

    Returns:
        是否可以完成任务
    """
    if current_time is None:
        current_time = datetime.now()

    frequency_type = task_config.get("frequency_type", FrequencyType.DAILY)
    frequency_config = task_config.get("frequency_config", {})

    if frequency_type == FrequencyType.DAILY:
        # 每天可以完成，检查当天是否超过次数限制
        return True  # 具体次数检查在调用处处理

    elif frequency_type == FrequencyType.WEEKLY:
        # 检查是否是允许的星期几
        days_of_week = frequency_config.get("days_of_week", [])
        if not days_of_week:  # 如果没有设置，默认所有天都可以
            return True
        return current_time.weekday() in days_of_week

    elif frequency_type == FrequencyType.MONTHLY:
        # 检查是否是允许的日期
        days_of_month = frequency_config.get("days_of_month", [])
        if not days_of_month:  # 如果没有设置，默认所有天都可以
            return True
        return current_time.day in days_of_month

    elif frequency_type == FrequencyType.YEARLY:
        # 检查是否是允许的月份和日期
        months_of_year = frequency_config.get("months_of_year", [])
        days_of_month = frequency_config.get("days_of_month", [])

        month_ok = not months_of_year or current_time.month in months_of_year
        day_ok = not days_of_month or current_time.day in days_of_month

        return month_ok and day_ok

    elif frequency_type == FrequencyType.CUSTOM:
        # 使用cron表达式检查
        cron_expr = frequency_config.get("custom_cron")
        if not cron_expr:
            return False

        try:
            # 检查当前时间是否匹配cron表达式
            cron = croniter.croniter(cron_expr, current_time)
            prev_time = cron.get_prev(datetime)
            next_time = cron.get_next(datetime)

            # 如果当前时间接近cron表达式定义的时间点，则认为可以完成
            time_diff = min(
                abs((current_time - prev_time).total_seconds()),
                abs((next_time - current_time).total_seconds())
            )

            # 允许5分钟的误差
            return time_diff <= 300  # 5分钟
        except Exception as e:
            logger.error(f"解析cron表达式失败: {cron_expr}, 错误: {str(e)}")
            return False

    return False


def get_max_completions(task_config: Dict[str, Any]) -> int:
    """
    获取当前周期内最大可完成次数

    Args:
        task_config: 任务配置

    Returns:
        最大可完成次数
    """
    frequency_type = task_config.get("frequency_type", FrequencyType.DAILY)
    frequency_config = task_config.get("frequency_config", {})

    if frequency_type == FrequencyType.DAILY:
        return frequency_config.get("times_per_day", 1)

    elif frequency_type == FrequencyType.WEEKLY:
        return frequency_config.get("times_per_week", 1)

    elif frequency_type == FrequencyType.MONTHLY:
        return frequency_config.get("times_per_month", 1)

    elif frequency_type == FrequencyType.YEARLY:
        return frequency_config.get("times_per_year", 1)

    elif frequency_type == FrequencyType.CUSTOM:
        # 对于自定义频率，通常每个时间点只能完成一次
        return 1

    return 1


def validate_frequency_config(frequency_type: str, frequency_config: Dict[str, Any]) -> bool:
    """
    验证频率配置是否有效

    Args:
        frequency_type: 频率类型
        frequency_config: 频率配置

    Returns:
        配置是否有效
    """
    if frequency_type == FrequencyType.DAILY:
        times_per_day = frequency_config.get("times_per_day", 1)
        return isinstance(times_per_day, int) and times_per_day > 0

    elif frequency_type == FrequencyType.WEEKLY:
        times_per_week = frequency_config.get("times_per_week", 1)
        days_of_week = frequency_config.get("days_of_week", [])

        valid_times = isinstance(times_per_week, int) and times_per_week > 0
        valid_days = all(0 <= day <= 6 for day in days_of_week) if days_of_week else True

        return valid_times and valid_days

    elif frequency_type == FrequencyType.MONTHLY:
        times_per_month = frequency_config.get("times_per_month", 1)
        days_of_month = frequency_config.get("days_of_month", [])

        valid_times = isinstance(times_per_month, int) and times_per_month > 0
        valid_days = all(1 <= day <= 31 for day in days_of_month) if days_of_month else True

        return valid_times and valid_days

    elif frequency_type == FrequencyType.YEARLY:
        times_per_year = frequency_config.get("times_per_year", 1)
        months_of_year = frequency_config.get("months_of_year", [])
        days_of_month = frequency_config.get("days_of_month", [])

        valid_times = isinstance(times_per_year, int) and times_per_year > 0
        valid_months = all(1 <= month <= 12 for month in months_of_year) if months_of_year else True
        valid_days = all(1 <= day <= 31 for day in days_of_month) if days_of_month else True

        return valid_times and valid_months and valid_days

    elif frequency_type == FrequencyType.CUSTOM:
        cron_expr = frequency_config.get("custom_cron")
        if not cron_expr:
            return False

        try:
            # 尝试解析cron表达式来验证其有效性
            croniter.croniter(cron_expr)
            return True
        except Exception:
            return False

    return False


def get_next_available_time(task_config: Dict[str, Any], current_time: datetime = None) -> Optional[datetime]:
    """
    获取下一个可以完成任务的时间

    Args:
        task_config: 任务配置
        current_time: 当前时间（默认为当前时间）

    Returns:
        下一个可用时间，如果无法确定则返回None
    """
    if current_time is None:
        current_time = datetime.now()

    frequency_type = task_config.get("frequency_type", FrequencyType.DAILY)
    frequency_config = task_config.get("frequency_config", {})

    if frequency_type == FrequencyType.DAILY:
        # 对于每日任务，下一个可用时间是明天
        return current_time + timedelta(days=1)

    elif frequency_type == FrequencyType.WEEKLY:
        # 对于每周任务，找到下一个允许的星期几
        days_of_week = frequency_config.get("days_of_week", [])
        if not days_of_week:
            # 如果没有限制，下一个可用时间是明天
            return current_time + timedelta(days=1)

        current_weekday = current_time.weekday()

        # 找到下一个允许的星期几
        for i in range(1, 8):
            next_weekday = (current_weekday + i) % 7
            if next_weekday in days_of_week:
                return current_time + timedelta(days=i)

        return None

    elif frequency_type == FrequencyType.MONTHLY:
        # 对于每月任务，找到下一个允许的日期
        days_of_month = frequency_config.get("days_of_month", [])
        if not days_of_month:
            # 如果没有限制，下一个可用时间是明天
            return current_time + timedelta(days=1)

        current_day = current_time.day
        current_month = current_time.month
        current_year = current_time.year

        # 找到下一个允许的日期
        for day in sorted(days_of_month):
            if day > current_day:
                try:
                    return datetime(current_year, current_month, day)
                except ValueError:
                    continue  # 无效日期（如2月30日）

        # 如果本月没有更多允许的日期，找下个月
        try:
            next_month = current_month + 1
            next_year = current_year
            if next_month > 12:
                next_month = 1
                next_year += 1

            next_day = min(days_of_month)
            return datetime(next_year, next_month, next_day)
        except ValueError:
            return None

    elif frequency_type == FrequencyType.YEARLY:
        # 对于每年任务，找到下一个允许的月份和日期
        months_of_year = frequency_config.get("months_of_year", [])
        days_of_month = frequency_config.get("days_of_month", [])

        if not months_of_year and not days_of_month:
            # 如果没有限制，下一个可用时间是明天
            return current_time + timedelta(days=1)

        current_month = current_time.month
        current_day = current_time.day
        current_year = current_time.year

        # 如果没有月份限制，使用所有月份
        if not months_of_year:
            months_of_year = list(range(1, 13))

        # 如果没有日期限制，使用所有日期
        if not days_of_month:
            days_of_month = list(range(1, 32))

        # 找到下一个允许的月份和日期
        for month in sorted(months_of_year):
            if month > current_month:
                try:
                    next_day = min(days_of_month)
                    return datetime(current_year, month, next_day)
                except ValueError:
                    continue

            elif month == current_month:
                for day in sorted(days_of_month):
                    if day > current_day:
                        try:
                            return datetime(current_year, month, day)
                        except ValueError:
                            continue

        # 如果今年没有更多允许的日期，找明年
        try:
            next_year = current_year + 1
            next_month = min(months_of_year)
            next_day = min(days_of_month)
            return datetime(next_year, next_month, next_day)
        except ValueError:
            return None

    elif frequency_type == FrequencyType.CUSTOM:
        # 对于自定义频率，使用cron表达式计算下一个时间
        cron_expr = frequency_config.get("custom_cron")
        if not cron_expr:
            return None

        try:
            cron = croniter.croniter(cron_expr, current_time)
            return cron.get_next(datetime)
        except Exception as e:
            logger.error(f"计算下一个cron时间失败: {cron_expr}, 错误: {str(e)}")
            return None

    return None