# crud/user_achievement.py
"""
用户成就模型的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional

from models import UserAchievement
from schemas import UserAchievementCreate, UserAchievementUpdate
from .base import CRUDBase


class UserAchievementCRUD(CRUDBase[UserAchievement, UserAchievementCreate, UserAchievementUpdate]):
    """
    用户成就模型的CRUD操作类
    """

    def get_by_user_and_achievement(
            self, db: Session, *, user_id: int, achievement_id: int
    ) -> Optional[UserAchievement]:
        """
        根据用户ID和成就ID获取用户成就记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            achievement_id: 成就ID

        Returns:
            用户成就记录或None
        """
        return (
            db.query(UserAchievement)
            .filter(
                and_(
                    UserAchievement.user_id == user_id,
                    UserAchievement.achievement_id == achievement_id
                )
            )
            .first()
        )

    def get_user_achievements(
            self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[UserAchievement]:
        """
        获取用户的所有成就记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            用户成就记录列表
        """
        return (
            db.query(UserAchievement)
            .filter(UserAchievement.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_achievement_users(
            self, db: Session, *, achievement_id: int, skip: int = 0, limit: int = 100
    ) -> List[UserAchievement]:
        """
        获取成就的所有用户记录

        Args:
            db: 数据库会话
            achievement_id: 成就ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            用户成就记录列表
        """
        return (
            db.query(UserAchievement)
            .filter(UserAchievement.achievement_id == achievement_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_unlocked_achievements(
            self, db: Session, *, user_id: int
    ) -> List[UserAchievement]:
        """
        获取用户已解锁的成就

        Args:
            db: 数据库会话
            user_id: 用户ID

        Returns:
            已解锁的成就记录列表
        """
        return (
            db.query(UserAchievement)
            .filter(
                and_(
                    UserAchievement.user_id == user_id,
                    UserAchievement.is_unlocked == True
                )
            )
            .all()
        )

    def count_unlocked(self, db: Session) -> int:
        """
        统计已解锁的成就数量

        Args:
            db: 数据库会话

        Returns:
            已解锁的成就数量
        """
        return (
            db.query(UserAchievement)
            .filter(UserAchievement.is_unlocked == True)
            .count()
        )

    def unlock_achievement(
            self, db: Session, *, user_id: int, achievement_id: int, progress: dict = None
    ) -> UserAchievement:
        """
        解锁用户成就

        Args:
            db: 数据库会话
            user_id: 用户ID
            achievement_id: 成就ID
            progress: 成就进度信息

        Returns:
            用户成就记录
        """
        # 获取现有记录或创建新记录
        user_achievement = self.get_by_user_and_achievement(
            db, user_id=user_id, achievement_id=achievement_id
        )

        if user_achievement:
            # 更新现有记录
            user_achievement.is_unlocked = True
            if progress:
                user_achievement.progress = progress
        else:
            # 创建新记录
            user_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=achievement_id,
                is_unlocked=True,
                progress=progress or {}
            )
            db.add(user_achievement)

        db.commit()
        db.refresh(user_achievement)
        return user_achievement

    def update_progress(
            self, db: Session, *, user_id: int, achievement_id: int, progress: dict
    ) -> UserAchievement:
        """
        更新用户成就进度

        Args:
            db: 数据库会话
            user_id: 用户ID
            achievement_id: 成就ID
            progress: 成就进度信息

        Returns:
            用户成就记录
        """
        user_achievement = self.get_by_user_and_achievement(
            db, user_id=user_id, achievement_id=achievement_id
        )

        if not user_achievement:
            # 如果记录不存在，创建新记录
            user_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=achievement_id,
                is_unlocked=False,
                progress=progress
            )
            db.add(user_achievement)
        else:
            # 更新现有记录
            user_achievement.progress = progress

        db.commit()
        db.refresh(user_achievement)
        return user_achievement


# 创建用户成就CRUD实例
user_achievement = UserAchievementCRUD(UserAchievement)