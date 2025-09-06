# tests/test_tasks.py
"""
异步任务测试
测试Celery异步任务的功能
"""

import pytest
from unittest.mock import patch, MagicMock


def test_achievement_tasks(db_session, test_user, test_task, test_achievement):
    """
    测试成就相关任务
    """
    from app.tasks.achievement_tasks import (
        check_achievements_hourly,
        check_daily_streak_achievements,
        check_user_achievements_task
    )
    from app.crud.task_completion import task_completion as crud_completion

    # 创建任务完成记录（满足成就条件）
    for i in range(5):
        completion_data = {
            "user_id": test_user.id,
            "task_id": test_task.id
        }
        crud_completion.create(db_session, obj_in=completion_data)

    # 测试检查用户成就任务
    with patch('app.tasks.achievement_tasks.logger') as mock_logger:
        check_user_achievements_task(test_user.id)

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0

    # 测试检查每日连续成就任务
    with patch('app.tasks.achievement_tasks.logger') as mock_logger:
        check_daily_streak_achievements()

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0

    # 测试检查所有成就任务
    with patch('app.tasks.achievement_tasks.logger') as mock_logger:
        check_achievements_hourly()

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0


def test_cleanup_tasks(db_session, test_user, test_task):
    """
    测试清理相关任务
    """
    from app.tasks.cleanup_tasks import (
        cleanup_old_task_completions,
        cleanup_inactive_users
    )
    from app.crud.task_completion import task_completion as crud_completion
    from datetime import datetime, timedelta

    # 创建旧的任务完成记录
    old_completion_data = {
        "user_id": test_user.id,
        "task_id": test_task.id,
        "completed_at": datetime.now() - timedelta(days=400)  # 超过1年
    }

    crud_completion.create(db_session, obj_in=old_completion_data)

    # 测试清理旧的任务完成记录
    with patch('app.tasks.cleanup_tasks.logger') as mock_logger:
        cleanup_old_task_completions(days_to_keep=365)

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0

    # 测试清理不活跃用户
    with patch('app.tasks.cleanup_tasks.logger') as mock_logger:
        cleanup_inactive_users(days_inactive=180)

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0


def test_notification_tasks(db_session, test_user, test_achievement):
    """
    测试通知相关任务
    """
    from app.tasks.notification_tasks import (
        send_weekly_reports,
        send_monthly_reports,
        send_achievement_notification
    )

    # 测试发送成就通知
    with patch('app.tasks.notification_tasks.logger') as mock_logger:
        send_achievement_notification(test_user.id, test_achievement.id)

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0

    # 测试发送周报
    with patch('app.tasks.notification_tasks.logger') as mock_logger:
        send_weekly_reports()

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0

    # 测试发送月报
    with patch('app.tasks.notification_tasks.logger') as mock_logger:
        send_monthly_reports()

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0


def test_task_reminders(db_session, test_user, test_task):
    """
    测试任务提醒任务
    """
    from app.tasks.notification_tasks import check_task_reminders

    # 测试检查任务提醒
    with patch('app.tasks.notification_tasks.logger') as mock_logger:
        check_task_reminders()

        # 验证日志被调用
        assert mock_logger.info.called
        assert mock_logger.error.call_count == 0