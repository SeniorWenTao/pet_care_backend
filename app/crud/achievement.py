# crud/achievement.py
"""
成就模型的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from models import Achievement
from schemas import AchievementCreate, AchievementUpdate
from .base import CRUDBase


class AchievementCRUD(CRUDBase[Achievement, AchievementCreate, AchievementUpdate]):
    """
    成就模型的CRUD操作类
    """

    def get_by_name(self, db: Session, *, name: str) -> Optional[Achievement]:
        """
        根据名称获取成就

        Args:
            db: 数据库会话
            name: 成就名称

        Returns:
            成就对象或None
        """
        return db.query(Achievement).filter(Achievement.name == name).first()

    def get_active_achievements(self, db: Session) -> List[Achievement]:
        """
        获取所有活跃的成就

        Args:
            db: 数据库会话

        Returns:
            活跃成就列表
        """
        return db.query(Achievement).filter(Achievement.is_active == True).all()

    def get_by_condition_type(
            self, db: Session, *, condition_type: str
    ) -> List[Achievement]:
        """
        根据条件类型获取成就

        Args:
            db: 数据库会话
            condition_type: 条件类型

        Returns:
            成就列表
        """
        return (
            db.query(Achievement)
            .filter(Achievement.condition_type == condition_type)
            .all()
        )

    def get_popular_achievements(self, db: Session, *, limit: int = 10) -> List[Achievement]:
        """
        获取最受欢迎的成就（按解锁用户数量排序）

        Args:
            db: 数据库会话
            limit: 返回的记录数限制

        Returns:
            成就列表
        """
        return (
            db.query(Achievement, func.count(UserAchievement.user_id).label('user_count'))
            .join(Achievement.user_achievements)
            .group_by(Achievement.id)
            .order_by(func.count(UserAchievement.user_id).desc())
            .limit(limit)
            .all()
        )


# 创建成就CRUD实例
achievement = AchievementCRUD(Achievement)