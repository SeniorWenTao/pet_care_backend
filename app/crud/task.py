# crud/task.py
"""
任务模型的CRUD操作
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from models import Task
from schemas import TaskCreate, TaskUpdate
from .base import CRUDBase


class TaskCRUD(CRUDBase[Task, TaskCreate, TaskUpdate]):
    """
    任务模型的CRUD操作类
    """

    def get_by_name(self, db: Session, *, name: str) -> Optional[Task]:
        """
        根据名称获取任务

        Args:
            db: 数据库会话
            name: 任务名称

        Returns:
            任务对象或None
        """
        return db.query(Task).filter(Task.name == name).first()

    def get_by_pet(self, db: Session, *, pet_id: int) -> List[Task]:
        """
        获取指定宠物的所有任务

        Args:
            db: 数据库会话
            pet_id: 宠物ID

        Returns:
            任务列表
        """
        return db.query(Task).filter(Task.pet_id == pet_id).all()

    def get_active_tasks(self, db: Session) -> List[Task]:
        """
        获取所有活跃的任务

        Args:
            db: 数据库会话

        Returns:
            活跃任务列表
        """
        return db.query(Task).filter(Task.is_active == True).all()

    def get_tasks_by_frequency(
            self, db: Session, *, frequency_type: str
    ) -> List[Task]:
        """
        根据频率类型获取任务

        Args:
            db: 数据库会话
            frequency_type: 频率类型

        Returns:
            任务列表
        """
        return db.query(Task).filter(Task.frequency_type == frequency_type).all()

    def get_popular_tasks(self, db: Session, *, limit: int = 10) -> List[Task]:
        """
        获取最受欢迎的任务（按完成次数排序）

        Args:
            db: 数据库会话
            limit: 返回的记录数限制

        Returns:
            任务列表
        """
        return (
            db.query(Task, func.count(TaskCompletion.id).label('completion_count'))
            .join(Task.completions)
            .group_by(Task.id)
            .order_by(func.count(TaskCompletion.id).desc())
            .limit(limit)
            .all()
        )


# 创建任务CRUD实例
task = TaskCRUD(Task)