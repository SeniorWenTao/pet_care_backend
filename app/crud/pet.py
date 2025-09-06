# crud/pet.py
"""
宠物模型的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from models import Pet
from schemas import PetCreate, PetUpdate
from .base import CRUDBase


class PetCRUD(CRUDBase[Pet, PetCreate, PetUpdate]):
    """
    宠物模型的CRUD操作类
    """

    def get_by_name(self, db: Session, *, name: str) -> Optional[Pet]:
        """
        根据名称获取宠物

        Args:
            db: 数据库会话
            name: 宠物名称

        Returns:
            宠物对象或None
        """
        return db.query(Pet).filter(Pet.name == name).first()

    def get_active_pets(self, db: Session) -> List[Pet]:
        """
        获取所有活跃的宠物

        Args:
            db: 数据库会话

        Returns:
            活跃宠物列表
        """
        return db.query(Pet).filter(Pet.is_active == True).all()

    def get_pets_with_affinity(
            self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[Pet]:
        """
        获取用户有互动记录的宠物

        Args:
            db: 数据库会话
            user_id: 用户ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            宠物列表
        """
        return (
            db.query(Pet)
            .join(Pet.affinities)
            .filter(PetAffinity.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_popular_pets(self, db: Session, *, limit: int = 10) -> List[Pet]:
        """
        获取最受欢迎的宠物（按互动用户数量排序）

        Args:
            db: 数据库会话
            limit: 返回的记录数限制

        Returns:
            宠物列表
        """
        return (
            db.query(Pet, func.count(PetAffinity.user_id).label('user_count'))
            .join(Pet.affinities)
            .group_by(Pet.id)
            .order_by(func.count(PetAffinity.user_id).desc())
            .limit(limit)
            .all()
        )


# 创建宠物CRUD实例
pet = PetCRUD(Pet)