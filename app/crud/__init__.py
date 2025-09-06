# crud/__init__.py
"""
CRUD操作模块
提供对所有数据模型的创建、读取、更新和删除操作
"""

from .base import CRUDBase
from .user import UserCRUD
from .pet import pet, PetCRUD
from .pet_affinity import pet_affinity, PetAffinityCRUD
from .task import task, TaskCRUD
from .task_completion import task_completion, TaskCompletionCRUD
from .achievement import achievement, AchievementCRUD
from .user_achievement import user_achievement, UserAchievementCRUD

# 导出所有CRUD实例
__all__ = [
    "user",
    "pet",
    "pet_affinity",
    "task",
    "task_completion",
    "achievement",
    "user_achievement",
    "CRUDBase",
    "UserCRUD",
    "PetCRUD",
    "PetAffinityCRUD",
    "TaskCRUD",
    "TaskCompletionCRUD",
    "AchievementCRUD",
    "UserAchievementCRUD",
]