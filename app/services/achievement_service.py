# services/achievement_service.py
"""
成就相关服务
处理成就检查、解锁和进度跟踪等业务逻辑
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

import models
from app.crud import (
    achievement as crud_achievement,
    user_achievement as crud_user_achievement,
    task_completion as crud_completion,
    pet_affinity as crud_affinity
)

logger = logging.getLogger(__name__)


class AchievementService:
    """
    成就服务类
    处理成就相关的业务逻辑
    """

    def __init__(self, db: Session):
        """
        初始化成就服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def check_achievements_after_task(self, user_id: int, task_id: int) -> List[models.UserAchievement]:
        """
        完成任务后检查成就

        Args:
            user_id: 用户ID
            task_id: 任务ID

        Returns:
            新解锁的成就列表
        """
        # 获取所有未解锁的成就
        unlocked_achievements = self.get_unlocked_achievements(user_id)
        unlocked_achievement_ids = [ua.achievement_id for ua in unlocked_achievements]

        # 获取所有未解锁的成就
        achievements_to_check = crud_achievement.get_multi(self.db)
        achievements_to_check = [a for a in achievements_to_check if a.id not in unlocked_achievement_ids]

        newly_unlocked = []

        for achievement in achievements_to_check:
            # 检查成就条件
            progress = self.calculate_achievement_progress(user_id, achievement)

            # 如果成就达成，解锁成就
            if progress.get('completed', False):
                user_achievement = self.unlock_achievement(
                    user_id, achievement.id, progress
                )
                newly_unlocked.append(user_achievement)
                logger.info(f"用户 {user_id} 解锁了成就: {achievement.name}")

        return newly_unlocked

    def check_all_achievements(self, user_id: int) -> List[models.UserAchievement]:
        """
        检查用户的所有成就

        Args:
            user_id: 用户ID

        Returns:
            新解锁的成就列表
        """
        # 获取所有成就
        achievements = crud_achievement.get_multi(self.db)

        newly_unlocked = []

        for achievement in achievements:
            # 检查是否已解锁
            existing = crud_user_achievement.get_by_user_and_achievement(
                self.db, user_id=user_id, achievement_id=achievement.id
            )

            if existing and existing.is_unlocked:
                continue

            # 检查成就条件
            progress = self.calculate_achievement_progress(user_id, achievement)

            # 如果成就达成，解锁成就
            if progress.get('completed', False):
                user_achievement = self.unlock_achievement(
                    user_id, achievement.id, progress
                )
                newly_unlocked.append(user_achievement)
                logger.info(f"用户 {user_id} 解锁了成就: {achievement.name}")
            elif existing:
                # 更新进度
                self.update_achievement_progress(
                    user_id, achievement.id, progress
                )

        return newly_unlocked

    def calculate_achievement_progress(self, user_id: int, achievement: models.Achievement) -> Dict[str, Any]:
        """
        计算成就进度

        Args:
            user_id: 用户ID
            achievement: 成就对象

        Returns:
            进度信息字典
        """
        config = achievement.condition_config
        achievement_type = achievement.condition_type

        if achievement_type == "streak":
            # 连续完成某任务的成就
            task_name = config.get("task_name")
            required_days = config.get("days", 7)

            # 检查最近required_days天是否每天都完成了该任务
            streak = 0
            current_date = datetime.now().date()

            for i in range(required_days):
                check_date = current_date - timedelta(days=i)
                start_datetime = datetime.combine(check_date, datetime.min.time())
                end_datetime = datetime.combine(check_date, datetime.max.time())

                completed = crud_completion.get_recent_completion(
                    self.db,
                    user_id=user_id,
                    task_id=self._get_task_id_by_name(task_name),
                    after_date=start_datetime
                )

                if completed:
                    streak += 1
                else:
                    break

            return {
                "current": streak,
                "target": required_days,
                "completed": streak >= required_days
            }

        elif achievement_type == "total_completions":
            # 总完成次数成就
            task_name = config.get("task_name")
            required_count = config.get("count", 10)

            completions_count = crud_completion.get_completions_count(
                self.db,
                user_id=user_id,
                task_id=self._get_task_id_by_name(task_name)
            )

            return {
                "current": completions_count,
                "target": required_count,
                "completed": completions_count >= required_count
            }

        elif achievement_type == "affinity":
            # 好感度成就
            pet_name = config.get("pet_name")
            required_affinity = config.get("affinity", 100)

            affinity = crud_affinity.get_by_user_and_pet(
                self.db,
                user_id=user_id,
                pet_id=self._get_pet_id_by_name(pet_name)
            )

            current_affinity = affinity.affinity_value if affinity else 0

            return {
                "current": current_affinity,
                "target": required_affinity,
                "completed": current_affinity >= required_affinity
            }

        elif achievement_type == "multiple_pets":
            # 多宠物成就（与多个宠物达到一定好感度）
            required_affinity = config.get("affinity", 30)
            required_count = config.get("count", 3)

            # 获取所有达到要求好感度的宠物数量
            affinities = crud_affinity.get_user_affinities(self.db, user_id=user_id)
            count = sum(1 for a in affinities if a.affinity_value >= required_affinity)

            return {
                "current": count,
                "target": required_count,
                "completed": count >= required_count
            }

        return {"current": 0, "target": 1, "completed": False}

    def unlock_achievement(self, user_id: int, achievement_id: int, progress: Dict[str, Any]) -> models.UserAchievement:
        """
        解锁用户成就

        Args:
            user_id: 用户ID
            achievement_id: 成就ID
            progress: 进度信息

        Returns:
            用户成就记录
        """
        return crud_user_achievement.unlock_achievement(
            self.db,
            user_id=user_id,
            achievement_id=achievement_id,
            progress=progress
        )

    def update_achievement_progress(self, user_id: int, achievement_id: int,
                                    progress: Dict[str, Any]) -> models.UserAchievement:
        """
        更新用户成就进度

        Args:
            user_id: 用户ID
            achievement_id: 成就ID
            progress: 进度信息

        Returns:
            用户成就记录
        """
        return crud_user_achievement.update_progress(
            self.db,
            user_id=user_id,
            achievement_id=achievement_id,
            progress=progress
        )

    def get_user_achievements(self, user_id: int) -> List[models.UserAchievement]:
        """
        获取用户的所有成就记录

        Args:
            user_id: 用户ID

        Returns:
            用户成就记录列表
        """
        return crud_user_achievement.get_user_achievements(self.db, user_id=user_id)

    def get_unlocked_achievements(self, user_id: int) -> List[models.UserAchievement]:
        """
        获取用户已解锁的成就

        Args:
            user_id: 用户ID

        Returns:
            已解锁的成就记录列表
        """
        return crud_user_achievement.get_unlocked_achievements(self.db, user_id=user_id)

    def get_achievement_progress(self, user_id: int, achievement_id: int) -> Dict[str, Any]:
        """
        获取用户特定成就的进度

        Args:
            user_id: 用户ID
            achievement_id: 成就ID

        Returns:
            进度信息字典
        """
        user_achievement = crud_user_achievement.get_by_user_and_achievement(
            self.db, user_id=user_id, achievement_id=achievement_id
        )

        if user_achievement:
            return user_achievement.progress

        # 如果还没有记录，计算当前进度
        achievement = crud_achievement.get(self.db, id=achievement_id)
        if not achievement:
            return {"current": 0, "target": 1, "completed": False}

        return self.calculate_achievement_progress(user_id, achievement)

    def _get_task_id_by_name(self, task_name: str) -> Optional[int]:
        """
        根据任务名称获取任务ID

        Args:
            task_name: 任务名称

        Returns:
            任务ID或None
        """
        from app.crud import task as crud_task
        task = crud_task.get_by_name(self.db, name=task_name)
        return task.id if task else None

    def _get_pet_id_by_name(self, pet_name: str) -> Optional[int]:
        """
        根据宠物名称获取宠物ID

        Args:
            pet_name: 宠物名称

        Returns:
            宠物ID或None
        """
        from app.crud import pet as crud_pet
        pet = crud_pet.get_by_name(self.db, name=pet_name)
        return pet.id if pet else None