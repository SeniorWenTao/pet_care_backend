# app/api/endpoints/achievements.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.api.dependencies import get_db, get_current_user, get_current_admin_user
from app import crud
import schemas
import models

router = APIRouter()

@router.get("/", response_model=List[schemas.Achievement])
async def read_achievements(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取所有成就列表
    """
    achievements = crud.achievement.get_multi(db, skip=skip, limit=limit)
    return achievements

@router.get("/{achievement_id}", response_model=schemas.Achievement)
async def read_achievement(
    achievement_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    根据ID获取成就信息
    """
    achievement = crud.achievement.get(db, id=achievement_id)
    if not achievement:
        raise HTTPException(status_code=404, detail="成就不存在")
    return achievement

@router.post("/", response_model=schemas.Achievement)
async def create_achievement(
    achievement_in: schemas.AchievementCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    创建新成就（仅管理员）
    """
    return crud.achievement.create(db, obj_in=achievement_in)

@router.put("/{achievement_id}", response_model=schemas.Achievement)
async def update_achievement(
    achievement_id: int,
    achievement_in: schemas.AchievementUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    更新成就（仅管理员）
    """
    achievement = crud.achievement.get(db, id=achievement_id)
    if not achievement:
        raise HTTPException(status_code=404, detail="成就不存在")
    return crud.achievement.update(db, db_obj=achievement, obj_in=achievement_in)

@router.delete("/{achievement_id}")
async def delete_achievement(
    achievement_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    删除成就（仅管理员）
    """
    achievement = crud.achievement.get(db, id=achievement_id)
    if not achievement:
        raise HTTPException(status_code=404, detail="成就不存在")
    crud.achievement.remove(db, id=achievement_id)
    return {"message": "成就删除成功"}