# app/api/endpoints/stats.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.api.dependencies import get_db, get_current_user
import schemas
import models
from app.services import stats_service

router = APIRouter()

@router.get("/user", response_model=schemas.UserStats)
async def get_user_stats(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户的统计信息
    """
    return stats_service.get_user_stats(db, user_id=current_user.id, days=days)

@router.get("/user/affinity-chart", response_model=Dict[str, Any])
async def get_user_affinity_chart(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户的好感度图表数据
    """
    return stats_service.get_user_affinity_chart_data(db, user_id=current_user.id)

@router.get("/user/completion-chart", response_model=Dict[str, Any])
async def get_user_completion_chart(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户的任务完成图表数据
    """
    return stats_service.get_user_completion_chart_data(db, user_id=current_user.id, days=days)

@router.get("/user/achievement-chart", response_model=Dict[str, Any])
async def get_user_achievement_chart(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户的成就图表数据
    """
    return stats_service.get_user_achievement_chart_data(db, user_id=current_user.id)