# crud/pet_affinity.py
"""
宠物好感度模型的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime

from models import PetAffinity
from schemas import PetAffinityCreate, PetAffinityUpdate
from .base import CRUDBase


class PetAffinityCRUD(CRUDBase[PetAffinity, PetAffinityCreate, PetAffinityUpdate]):
    """
    宠物好感度模型的CRUD操作类
    """

    def get_by_user_and_pet(
            self, db: Session, *, user_id: int, pet_id: int
    ) -> Optional[PetAffinity]:
        """
        根据用户ID和宠物ID获取好感度记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            pet_id: 宠物ID

        Returns:
            好感度记录或None
        """
        return (
            db.query(PetAffinity)
            .filter(
                and_(
                    PetAffinity.user_id == user_id,
                    PetAffinity.pet_id == pet_id
                )
            )
            .first()
        )

    def get_user_affinities(
            self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[PetAffinity]:
        """
        获取用户的所有宠物好感度记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            好感度记录列表
        """
        return (
            db.query(PetAffinity)
            .filter(PetAffinity.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_pet_affinities(
            self, db: Session, *, pet_id: int, skip: int = 0, limit: int = 100
    ) -> List[PetAffinity]:
        """
        获取宠物的所有用户好感度记录

        Args:
            db: 数据库会话
            pet_id: 宠物ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            好感度记录列表
        """
        return (
            db.query(PetAffinity)
            .filter(PetAffinity.pet_id == pet_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_affinity(
            self, db: Session, *, user_id: int, pet_id: int, amount: float
    ) -> PetAffinity:
        """
        更新用户与宠物的好感度

        Args:
            db: 数据库会话
            user_id: 用户ID
            pet_id: 宠物ID
            amount: 要增加的好感度值

        Returns:
            更新后的好感度记录
        """
        # 获取现有记录或创建新记录
        affinity = self.get_by_user_and_pet(db, user_id=user_id, pet_id=pet_id)

        if affinity:
            # 更新现有记录
            affinity.affinity_value += amount
            affinity.last_interaction = datetime.now()
        else:
            # 创建新记录
            affinity = PetAffinity(
                user_id=user_id,
                pet_id=pet_id,
                affinity_value=amount,
                last_interaction=datetime.now()
            )
            db.add(affinity)

        db.commit()
        db.refresh(affinity)
        return affinity

    def get_top_affinities(
            self, db: Session, *, user_id: int, limit: int = 5
    ) -> List[PetAffinity]:
        """
        获取用户好感度最高的宠物记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            limit: 返回的记录数限制

        Returns:
            好感度记录列表
        """
        return (
            db.query(PetAffinity)
            .filter(PetAffinity.user_id == user_id)
            .order_by(PetAffinity.affinity_value.desc())
            .limit(limit)
            .all()
        )


# 创建宠物好感度CRUD实例
pet_affinity = PetAffinityCRUD(PetAffinity)