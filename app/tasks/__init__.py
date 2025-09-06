# tasks/__init__.py
"""
异步任务模块
包含所有 Celery 异步任务的定义
"""

from .achievement_tasks import (
    check_achievements_hourly,
    check_daily_streak_achievements,
    check_user_achievements_task,
    check_achievements_after_task_completion
)

from .cleanup_tasks import (
    cleanup_old_task_completions,
    cleanup_inactive_users,
    cleanup_expired_sessions,
    cleanup_old_notifications,
    backup_database
)

from .notification_tasks import (
    send_weekly_reports,
    send_monthly_reports,
    check_task_reminders,
    send_achievement_notification,
    send_birthday_greetings
)

# 导出所有任务函数
__all__ = [
    "check_achievements_hourly",
    "check_daily_streak_achievements",
    "check_user_achievements_task",
    "check_achievements_after_task_completion",
    "cleanup_old_task_completions",
    "cleanup_inactive_users",
    "cleanup_expired_sessions",
    "cleanup_old_notifications",
    "backup_database",
    "send_weekly_reports",
    "send_monthly_reports",
    "check_task_reminders",
    "send_achievement_notification",
    "send_birthday_greetings"
]