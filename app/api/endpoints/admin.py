# app/api/endpoints/admin.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.api.dependencies import get_db, get_current_admin_user
from app import crud
import schemas
import models

router = APIRouter()


@router.get("/users", response_model=List[schemas.User])
async def read_all_users(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin_user)
):
    """
    获取所有用户列表（仅管理员）
    """
    users = crud.user.get_multi(db, skip=skip, limit=limit)
    return users


@router.get("/task-completions", response_model=List[schemas.TaskCompletion])
async def read_all_task_completions(
        start_date: datetime = None,
        end_date: datetime = None,
        user_id: int = None,
        task_id: int = None,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin_user)
):
    """
    获取所有任务完成记录（仅管理员）
    """
    if not start_date:
        start_date = datetime.now() - timedelta(days=30)
    if not end_date:
        end_date = datetime.now()

    completions = crud.task_completion.get_by_date_range(
        db, start_date=start_date, end_date=end_date,
        user_id=user_id, task_id=task_id
    )
    return completions


@router.get("/stats/overview", response_model=Dict[str, Any])
async def get_system_overview(
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin_user)
):
    """
    获取系统概览统计（仅管理员）
    """
    # 用户总数
    user_count = crud.user.count(db)

    # 活跃用户数（最近7天有活动的用户）
    active_user_count = crud.user.count_active_users(db, days=7)

    # 任务完成总数
    completion_count = crud.task_completion.count(db)

    # 今日任务完成数
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_completion_count = crud.task_completion.count_by_date_range(
        db, start_date=today_start
    )

    # 宠物总数
    pet_count = crud.pet.count(db)

    # 成就解锁总数
    achievement_unlock_count = crud.user_achievement.count_unlocked(db)

    return {
        "user_count": user_count,
        "active_user_count": active_user_count,
        "completion_count": completion_count,
        "today_completion_count": today_completion_count,
        "pet_count": pet_count,
        "achievement_unlock_count": achievement_unlock_count
    }


@router.get("/stats/daily-completions", response_model=Dict[str, Any])
async def get_daily_completion_stats(
        days: int = 30,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin_user)
):
    """
    获取每日任务完成统计（仅管理员）
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    daily_stats = crud.task_completion.get_daily_stats(
        db, start_date=start_date, end_date=end_date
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
        "labels": labels,
        "data": data
    }