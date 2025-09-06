# services/affinity_service.py
"""
好感度相关服务
处理宠物好感度的业务逻辑
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Any
import logging

import schemas
import models
from app.crud import pet_affinity as crud_affinity

logger = logging.getLogger(__name__)


class AffinityService:
    """
    好感度服务类
    处理宠物好感度相关的业务逻辑
    """

    def __init__(self, db: Session):
        """
        初始化好感度服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def update_affinity(self, user_id: int, pet_id: int, amount: float) -> models.PetAffinity:
        """
        更新用户与宠物的好感度

        Args:
            user_id: 用户ID
            pet_id: 宠物ID
            amount: 要增加的好感度值

        Returns:
            更新后的好感度记录
        """
        return crud_affinity.update_affinity(
            self.db, user_id=user_id, pet_id=pet_id, amount=amount
        )

    def get_user_affinities(self, user_id: int) -> List[models.PetAffinity]:
        """
        获取用户的所有宠物好感度记录

        Args:
            user_id: 用户ID

        Returns:
            好感度记录列表
        """
        return crud_affinity.get_user_affinities(self.db, user_id=user_id)

    def get_pet_affinity(self, user_id: int, pet_id: int) -> models.PetAffinity:
        """
        获取用户与特定宠物的好感度记录

        Args:
            user_id: 用户ID
            pet_id: 宠物ID

        Returns:
            好感度记录
        """
        affinity = crud_affinity.get_by_user_and_pet(
            self.db, user_id=user_id, pet_id=pet_id
        )

        if not affinity:
            # 如果不存在，创建一个初始记录
            affinity = crud_affinity.create(
                self.db,
                obj_in=schemas.PetAffinityCreate(
                    user_id=user_id,
                    pet_id=pet_id,
                    affinity_value=0.0
                )
            )

        return affinity

    def get_top_affinities(self, user_id: int, limit: int = 5) -> List[models.PetAffinity]:
        """
        获取用户好感度最高的宠物记录

        Args:
            user_id: 用户ID
            limit: 返回的记录数限制

        Returns:
            好感度记录列表
        """
        return crud_affinity.get_top_affinities(self.db, user_id=user_id, limit=limit)

    def get_affinity_chart_data(self, user_id: int) -> Dict[str, Any]:
        """
        获取用户好感度图表数据

        Args:
            user_id: 用户ID

        Returns:
            图表数据字典
        """
        affinities = self.get_user_affinities(user_id)

        # 提取宠物名称和好感度值
        labels = []
        data = []

        for affinity in affinities:
            labels.append(affinity.pet.name)
            data.append(affinity.affinity_value)

        return {
            "labels": labels,
            "data": data,
            "total_affinity": sum(data)
        }

    def get_affinity_level(self, affinity_value: float) -> Dict[str, Any]:
        """
        根据好感度值获取等级信息

        Args:
            affinity_value: 好感度值

        Returns:
            等级信息字典
        """
        # 定义好感度等级
        levels = [
            {"min": 0, "max": 10, "name": "陌生", "color": "#9e9e9e"},
            {"min": 10, "max": 30, "name": "熟悉", "color": "#4caf50"},
            {"min": 30, "max": 60, "name": "友好", "color": "#2196f3"},
            {"min": 60, "max": 100, "name": "亲密", "color": "#9c27b0"},
            {"min": 100, "max": float('inf'), "name": "挚友", "color": "#ff9800"}
        ]

        # 查找当前等级
        current_level = None
        next_level = None

        for i, level in enumerate(levels):
            if affinity_value >= level["min"] and affinity_value < level["max"]:
                current_level = level
                if i < len(levels) - 1:
                    next_level = levels[i + 1]
                break

        # 计算进度
        if current_level and next_level:
            progress = (affinity_value - current_level["min"]) / (next_level["min"] - current_level["min"]) * 100
            progress = min(max(progress, 0), 100)
        else:
            progress = 100

        return {
            "current_level": current_level,
            "next_level": next_level,
            "progress": progress
        }