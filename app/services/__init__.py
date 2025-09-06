# services/__init__.py
"""
业务服务模块
提供宠物养成系统的核心业务逻辑
"""

from .task_service import TaskService
from .affinity_service import AffinityService
from .achievement_service import AchievementService
from .stats_service import StatsService
from .notification_service import NotificationService
from .auth_service import AuthService
from .wechat_service import WeChatService

# 导出所有服务类
__all__ = [
    "TaskService",
    "AffinityService",
    "AchievementService",
    "StatsService",
    "NotificationService",
    "AuthService",
    "WeChatService",
]