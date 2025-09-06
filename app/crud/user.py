# crud/user.py
"""
用户模型的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from models import User
from schemas import UserCreate, UserUpdate
from .base import CRUDBase

logger = logging.getLogger(__name__)


class UserCRUD(CRUDBase[User, UserCreate, UserUpdate]):
    """
    用户模型的CRUD操作类
    """

    def get_by_openid(self, db: Session, *, openid: str) -> Optional[User]:
        """
        根据微信openid获取用户

        Args:
            db: 数据库会话
            openid: 微信openid

        Returns:
            用户对象或None
        """
        return db.query(User).filter(User.openid == openid).first()

    def get_by_nickname(self, db: Session, *, nickname: str) -> Optional[User]:
        """
        根据昵称获取用户

        Args:
            db: 数据库会话
            nickname: 用户昵称

        Returns:
            用户对象或None
        """
        return db.query(User).filter(User.nickname == nickname).first()

    def get_active_users(self, db: Session, *, days: int = 30) -> List[User]:
        """
        获取活跃用户（指定天数内有活动的用户）

        Args:
            db: 数据库会话
            days: 活跃天数阈值

        Returns:
            活跃用户列表
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        return (db.query(User).filter(User.is_active == True).filter(or_(User.created_at >= cutoff_date,User.id.in_(db.query(PetAffinity.user_id).filter(PetAffinity.last_interaction >= cutoff_date).subquery()))).all())

    def count_active_users(self, db: Session, *, days: int = 30) -> int:
        """
        统计活跃用户数量

        Args:
            db: 数据库会话
            days: 活跃天数阈值

        Returns:
            活跃用户数量
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        return (
            db.query(User)
            .filter(User.is_active == True)
            .filter(
                or_(
                    User.created_at >= cutoff_date,
                    User.id.in_(db.query(PetAffinity.user_id).filter(PetAffinity.last_interaction >= cutoff_date).subquery()
                    )
                )
            )
            .count()
        )

    def deactivate_inactive_users(self, db: Session, *, cutoff_date: datetime) -> int:
        """
        停用长时间未活动的用户

        Args:
            db: 数据库会话
            cutoff_date: 截止日期，早于此日期未活动的用户将被停用

        Returns:
            停用的用户数量
        """
        # 找到长时间未活动的用户
        inactive_users = (
            db.query(User)
            .filter(User.is_active == True)
            .filter(
                and_(
                    User.created_at < cutoff_date,
                    ~User.id.in_(db.query(PetAffinity.user_id).filter(PetAffinity.last_interaction >= cutoff_date).subquery()
                    )
                )
            )
            .all()
        )

        # 停用这些用户
        for user in inactive_users:
            user.is_active = False

        db.commit()
        return len(inactive_users)

    def authenticate_user(self, db: Session, *, username: str, password: str) -> Optional[User]:
        """
        用户认证（用于后台管理）

        Args:
            db: 数据库会话
            username: 用户名
            password: 密码

        Returns:
            认证成功的用户或None
        """
        # 这里简化实现，实际应用中应该使用安全的密码哈希验证
        user = self.get_by_nickname(db, nickname=username)
        if user and user.is_admin:
            # 在实际应用中，应该使用安全的密码验证
            # 这里简化实现，仅用于演示
            if password == "admin123":  # 示例密码
                return user
        return None


# 创建用户CRUD实例
user = UserCRUD(User)