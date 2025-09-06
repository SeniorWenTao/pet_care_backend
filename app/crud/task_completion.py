# crud/task_completion.py
"""
任务完成记录的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import datetime

from models import TaskCompletion
from schemas import TaskCompletionCreate, TaskCompletionUpdate
from .base import CRUDBase


class TaskCompletionCRUD(CRUDBase[TaskCompletion, TaskCompletionCreate, TaskCompletionUpdate]):
    """
    任务完成记录的CRUD操作类
    """

    def get_by_user_and_task(
            self, db: Session, *, user_id: int, task_id: int
    ) -> List[TaskCompletion]:
        """
        获取用户完成某个任务的所有记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            task_id: 任务ID

        Returns:
            完成记录列表
        """
        return (
            db.query(TaskCompletion)
            .filter(
                and_(
                    TaskCompletion.user_id == user_id,
                    TaskCompletion.task_id == task_id
                )
            )
            .all()
        )

    def get_user_completions(
            self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[TaskCompletion]:
        """
        获取用户的所有任务完成记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            完成记录列表
        """
        return (
            db.query(TaskCompletion)
            .filter(TaskCompletion.user_id == user_id)
            .order_by(TaskCompletion.completed_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_task_completions(
            self, db: Session, *, task_id: int, skip: int = 0, limit: int = 100
    ) -> List[TaskCompletion]:
        """
        获取某个任务的所有完成记录

        Args:
            db: 数据库会话
            task_id: 任务ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            完成记录列表
        """
        return (
            db.query(TaskCompletion)
            .filter(TaskCompletion.task_id == task_id)
            .order_by(TaskCompletion.completed_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_completions_count(
            self, db: Session, *, user_id: int, task_id: int, after_date: datetime = None
    ) -> int:
        """
        获取用户在指定时间后完成某任务的次数

        Args:
            db: 数据库会话
            user_id: 用户ID
            task_id: 任务ID
            after_date: 开始时间

        Returns:
            完成次数
        """
        query = db.query(func.count(TaskCompletion.id)).filter(
            TaskCompletion.user_id == user_id,
            TaskCompletion.task_id == task_id
        )

        if after_date:
            query = query.filter(TaskCompletion.completed_at >= after_date)

        return query.scalar()

    def get_recent_completion(
            self, db: Session, *, user_id: int, task_id: int, after_date: datetime = None
    ) -> Optional[TaskCompletion]:
        """
        获取用户在指定时间后最近一次完成任务记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            task_id: 任务ID
            after_date: 开始时间

        Returns:
            完成记录或None
        """
        query = db.query(TaskCompletion).filter(
            TaskCompletion.user_id == user_id,
            TaskCompletion.task_id == task_id
        )

        if after_date:
            query = query.filter(TaskCompletion.completed_at >= after_date)

        return query.order_by(TaskCompletion.completed_at.desc()).first()

    def get_daily_completion_stats(
            self, db: Session, *, user_id: int, task_id: Optional[int] = None,
            start_date: datetime, end_date: datetime
    ) -> List:
        """
        获取用户每日任务完成统计

        Args:
            db: 数据库会话
            user_id: 用户ID
            task_id: 任务ID（可选）
            start_date: 开始时间
            end_date: 结束时间

        Returns:
            统计结果列表，包含日期和完成次数
        """
        # 使用MySQL的DATE函数提取日期部分
        query = db.query(
            func.date(TaskCompletion.completed_at).label('date'),
            func.count(TaskCompletion.id).label('count')
        ).filter(
            TaskCompletion.user_id == user_id,
            TaskCompletion.completed_at >= start_date,
            TaskCompletion.completed_at <= end_date
        )

        if task_id:
            query = query.filter(TaskCompletion.task_id == task_id)

        return query.group_by(func.date(TaskCompletion.completed_at)).all()

    def get_by_date_range(
            self, db: Session, *, start_date: datetime, end_date: datetime,
            user_id: Optional[int] = None, task_id: Optional[int] = None
    ) -> List[TaskCompletion]:
        """
        获取指定日期范围内的完成记录

        Args:
            db: 数据库会话
            start_date: 开始时间
            end_date: 结束时间
            user_id: 用户ID（可选）
            task_id: 任务ID（可选）

        Returns:
            完成记录列表
        """
        query = db.query(TaskCompletion).filter(
            TaskCompletion.completed_at >= start_date,
            TaskCompletion.completed_at <= end_date
        )

        if user_id:
            query = query.filter(TaskCompletion.user_id == user_id)

        if task_id:
            query = query.filter(TaskCompletion.task_id == task_id)

        return query.order_by(TaskCompletion.completed_at.desc()).all()

    def count_by_date_range(
            self, db: Session, *, start_date: datetime, end_date: Optional[datetime] = None,
            user_id: Optional[int] = None, task_id: Optional[int] = None
    ) -> int:
        """
        统计指定日期范围内的完成记录数量

        Args:
            db: 数据库会话
            start_date: 开始时间
            end_date: 结束时间（可选）
            user_id: 用户ID（可选）
            task_id: 任务ID（可选）

        Returns:
            完成记录数量
        """
        query = db.query(func.count(TaskCompletion.id)).filter(
            TaskCompletion.completed_at >= start_date
        )

        if end_date:
            query = query.filter(TaskCompletion.completed_at <= end_date)

        if user_id:
            query = query.filter(TaskCompletion.user_id == user_id)

        if task_id:
            query = query.filter(TaskCompletion.task_id == task_id)

        return query.scalar()

    def delete_older_than(self, db: Session, *, cutoff_date: datetime) -> int:
        """
        删除早于指定日期的完成记录

        Args:
            db: 数据库会话
            cutoff_date: 截止日期

        Returns:
            删除的记录数量
        """
        result = db.query(TaskCompletion).filter(
            TaskCompletion.completed_at < cutoff_date
        ).delete()

        db.commit()
        return result


# 创建任务完成记录CRUD实例
task_completion = TaskCompletionCRUD(TaskCompletion)