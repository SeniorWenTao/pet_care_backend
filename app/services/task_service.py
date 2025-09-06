# services/task_service.py
"""
任务相关服务
处理任务完成、验证和统计等业务逻辑
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import logging

import schemas
import models
from app.crud import task as crud_task, task_completion as crud_completion
from app.utils.frequency_utils import can_complete_task, get_period_start, get_max_completions
from app.services.affinity_service import AffinityService
from app.services.achievement_service import AchievementService

logger = logging.getLogger(__name__)


class TaskService:
    """
    任务服务类
    处理任务相关的业务逻辑
    """

    def __init__(self, db: Session):
        """
        初始化任务服务

        Args:
            db: 数据库会话
        """
        self.db = db
        self.affinity_service = AffinityService(db)
        self.achievement_service = AchievementService(db)

    def complete_task(self, user_id: int, task_id: int) -> models.TaskCompletion:
        """
        完成任务并更新好感度

        Args:
            user_id: 用户ID
            task_id: 任务ID

        Returns:
            任务完成记录

        Raises:
            ValueError: 如果任务不存在、不可用或已完成
        """
        # 获取任务信息
        task = crud_task.get(self.db, id=task_id)
        if not task:
            raise ValueError("任务不存在")

        if not task.is_active:
            raise ValueError("任务已被禁用")

        # 验证任务是否可以完成
        self._validate_task_completion(user_id, task)

        # 创建任务完成记录
        completion = crud_completion.create_completion(
            self.db, user_id=user_id, task_id=task_id
        )

        # 更新好感度
        self.affinity_service.update_affinity(
            user_id=user_id,
            pet_id=task.pet_id,
            amount=task.affinity_reward
        )

        # 检查成就
        self.achievement_service.check_achievements_after_task(user_id, task_id)

        logger.info(f"用户 {user_id} 完成了任务 {task_id}")
        return completion

    def _validate_task_completion(self, user_id: int, task: models.Task) -> bool:
        """
        验证任务是否可以完成

        Args:
            user_id: 用户ID
            task: 任务对象

        Returns:
            是否可以完成

        Raises:
            ValueError: 如果任务不能完成
        """
        # 检查任务频率配置
        task_config = {
            "frequency_type": task.frequency_type,
            "frequency_config": task.frequency_config or {}
        }

        # 检查当前时间是否可以完成任务
        if not can_complete_task(task_config):
            raise ValueError("当前时间不能完成此任务")

        # 获取周期开始时间
        period_start = get_period_start(task_config)

        # 获取用户在当前周期内已完成次数
        completions_count = crud_completion.get_completions_count(
            self.db, user_id=user_id, task_id=task.id, after_date=period_start
        )

        # 获取最大允许完成次数
        max_completions = get_max_completions(task_config)

        # 检查是否超过限制
        if completions_count >= max_completions:
            raise ValueError(f"已达到本周期内最大完成次数 ({max_completions}次)")

        return True

    def get_user_task_stats(self, user_id: int, days: int = 30) -> List[schemas.DailyCompletionStats]:
        """
        获取用户任务完成统计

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

    def get_task_completion_chart_data(self, user_id: int, task_id: int, days: int = 30) -> Dict[str, Any]:
        """
        获取任务完成情况图表数据

        Args:
            user_id: 用户ID
            task_id: 任务ID
            days: 统计天数

        Returns:
            图表数据字典
        """
        # 获取任务信息
        task = crud_task.get(self.db, id=task_id)
        if not task:
            raise ValueError("任务不存在")

        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # 获取每日完成情况
        daily_completions = crud_completion.get_daily_completion_stats(
            self.db, user_id=user_id, task_id=task_id, start_date=start_date, end_date=end_date
        )

        # 构建图表数据
        labels = []
        data = []

        current_date = start_date.date()
        while current_date <= end_date.date():
            labels.append(current_date.isoformat())
            count = next(
                (stat.count for stat in daily_completions if stat.date == current_date),
                0
            )
            data.append(count)
            current_date += timedelta(days=1)

        return {
            "task_name": task.name,
            "labels": labels,
            "data": data,
            "frequency_type": task.frequency_type,
            "frequency_config": task.frequency_config
        }

    def get_user_task_summary(self, user_id: int) -> Dict[str, Any]:
        """
        获取用户任务完成摘要

        Args:
            user_id: 用户ID

        Returns:
            任务完成摘要
        """
        # 总完成次数
        total_completions = crud_completion.count_by_date_range(
            self.db, user_id=user_id
        )

        # 今日完成次数
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_completions = crud_completion.count_by_date_range(
            self.db, user_id=user_id, start_date=today_start
        )

        # 本周完成次数
        week_start = today_start - timedelta(days=datetime.now().weekday())
        week_completions = crud_completion.count_by_date_range(
            self.db, user_id=user_id, start_date=week_start
        )

        # 最常完成的任务
        from sqlalchemy import func
        favorite_task = (
            self.db.query(
                models.Task.name,
                func.count(models.TaskCompletion.id).label('completion_count')
            )
            .join(models.TaskCompletion)
            .filter(models.TaskCompletion.user_id == user_id)
            .group_by(models.Task.id)
            .order_by(func.count(models.TaskCompletion.id).desc())
            .first()
        )

        return {
            "total_completions": total_completions,
            "today_completions": today_completions,
            "week_completions": week_completions,
            "favorite_task": favorite_task[0] if favorite_task else None,
            "favorite_task_completions": favorite_task[1] if favorite_task else 0
        }