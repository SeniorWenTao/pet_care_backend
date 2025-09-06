# services/stats_service.py
"""
统计相关服务
处理数据统计和图表生成的业务逻辑
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
import logging

import schemas
from app.crud import (
    task_completion as crud_completion,
    pet_affinity as crud_affinity,
    user_achievement as crud_user_achievement
)

logger = logging.getLogger(__name__)


class StatsService:
    """
    统计服务类
    处理数据统计和图表生成的业务逻辑
    """

    def __init__(self, db: Session):
        """
        初始化统计服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def get_user_stats(self, user_id: int, days: int = 30) -> schemas.UserStats:
        """
        获取用户统计信息

        Args:
            user_id: 用户ID
            days: 统计天数

        Returns:
            用户统计信息
        """
        # 获取每日任务完成情况
        daily_completions = self._get_daily_completion_stats(user_id, days)

        # 获取宠物好感度统计
        pet_affinities = self._get_pet_affinity_stats(user_id)

        # 获取成就统计
        achievements = self._get_achievement_stats(user_id)

        return schemas.UserStats(
            daily_completions=daily_completions,
            pet_affinities=pet_affinities,
            achievements=achievements
        )

    def _get_daily_completion_stats(self, user_id: int, days: int) -> List[schemas.DailyCompletionStats]:
        """
        获取每日任务完成统计

        Args:
            user_id: 用户ID
            days: 统计天数

        Returns:
            每日完成统计列表
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # 获取每日完成数量
        daily_stats = crud_completion.get_daily_completion_stats(
            self.db, user_id=user_id, start_date=start_date, end_date=end_date
        )

        # 转换为响应模型
        result = []
        current_date = start_date.date()

        while current_date <= end_date.date():
            count = next(
                (stat.count for stat in daily_stats if stat.date == current_date),
                0
            )
            result.append(schemas.DailyCompletionStats(
                date=current_date.isoformat(),
                count=count
            ))
            current_date += timedelta(days=1)

        return result

    def _get_pet_affinity_stats(self, user_id: int) -> List[schemas.PetAffinityStats]:
        """
        获取宠物好感度统计

        Args:
            user_id: 用户ID

        Returns:
            宠物好感度统计列表
        """
        affinities = crud_affinity.get_user_affinities(self.db, user_id=user_id)

        return [
            schemas.PetAffinityStats(
                pet_name=affinity.pet.name,
                affinity_value=affinity.affinity_value
            )
            for affinity in affinities
        ]

    def _get_achievement_stats(self, user_id: int) -> List[schemas.AchievementStats]:
        """
        获取成就统计

        Args:
            user_id: 用户ID

        Returns:
            成就统计列表
        """
        # 获取所有成就
        from app.crud import achievement as crud_achievement
        achievements = crud_achievement.get_multi(self.db)

        # 获取用户已解锁的成就
        unlocked_achievements = crud_user_achievement.get_unlocked_achievements(
            self.db, user_id=user_id
        )
        unlocked_achievement_ids = {ua.achievement_id for ua in unlocked_achievements}

        return [
            schemas.AchievementStats(
                name=achievement.name,
                unlocked_count=1 if achievement.id in unlocked_achievement_ids else 0
            )
            for achievement in achievements
        ]

    def get_user_affinity_chart_data(self, user_id: int) -> Dict[str, Any]:
        """
        获取用户好感度图表数据

        Args:
            user_id: 用户ID

        Returns:
            图表数据字典
        """
        affinities = crud_affinity.get_user_affinities(self.db, user_id=user_id)

        # 提取宠物名称和好感度值
        labels = []
        data = []

        for affinity in affinities:
            labels.append(affinity.pet.name)
            data.append(affinity.affinity_value)

        return {
            "type": "pie",
            "labels": labels,
            "data": data,
            "title": "宠物好感度分布"
        }

    def get_user_completion_chart_data(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """
        获取用户任务完成图表数据

        Args:
            user_id: 用户ID
            days: 统计天数

        Returns:
            图表数据字典
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # 获取每日完成数量
        daily_stats = crud_completion.get_daily_completion_stats(
            self.db, user_id=user_id, start_date=start_date, end_date=end_date
        )

        # 构建图表数据
        labels = []
        data = []

        current_date = start_date.date()
        while current_date <= end_date.date():
            labels.append(current_date.isoformat())
            count = next(
                (stat.count for stat in daily_stats if stat.date == current_date),
                0
            )
            data.append(count)
            current_date += timedelta(days=1)

        return {
            "type": "line",
            "labels": labels,
            "data": data,
            "title": f"最近{days}天任务完成情况"
        }

    def get_user_achievement_chart_data(self, user_id: int) -> Dict[str, Any]:
        """
        获取用户成就图表数据

        Args:
            user_id: 用户ID

        Returns:
            图表数据字典
        """
        # 获取所有成就
        from app.crud import achievement as crud_achievement
        achievements = crud_achievement.get_multi(self.db)

        # 获取用户已解锁的成就
        unlocked_achievements = crud_user_achievement.get_unlocked_achievements(
            self.db, user_id=user_id
        )
        unlocked_achievement_ids = {ua.achievement_id for ua in unlocked_achievements}

        unlocked_count = len(unlocked_achievement_ids)
        total_count = len(achievements)

        return {
            "type": "doughnut",
            "labels": ["已解锁", "未解锁"],
            "data": [unlocked_count, total_count - unlocked_count],
            "title": "成就完成情况"
        }

    def get_system_stats(self) -> Dict[str, Any]:
        """
        获取系统统计信息（管理员用）

        Returns:
            系统统计信息字典
        """
        from app.crud import (
            user as crud_user,
            pet as crud_pet
        )

        # 用户总数
        user_count = crud_user.count(self.db)

        # 活跃用户数（最近7天有活动的用户）
        active_user_count = crud_user.count_active_users(self.db, days=7)

        # 任务完成总数
        completion_count = crud_completion.count(self.db)

        # 今日任务完成数
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_completion_count = crud_completion.count_by_date_range(
            self.db, start_date=today_start
        )

        # 宠物总数
        pet_count = crud_pet.count(self.db)

        # 成就解锁总数
        achievement_unlock_count = crud_user_achievement.count_unlocked(self.db)

        return {
            "user_count": user_count,
            "active_user_count": active_user_count,
            "completion_count": completion_count,
            "today_completion_count": today_completion_count,
            "pet_count": pet_count,
            "achievement_unlock_count": achievement_unlock_count
        }