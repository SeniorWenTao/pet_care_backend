# app/api/endpoints/users.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_current_user
from app import crud
import schemas
import models

router = APIRouter()

@router.get("/me", response_model=schemas.User)
async def read_user_me(
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户信息
    """
    return current_user

@router.put("/me", response_model=schemas.User)
async def update_user_me(
    user_in: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    更新当前用户信息
    """
    return crud.user.update(db, db_obj=current_user, obj_in=user_in)

@router.get("/me/pets", response_model=list[schemas.PetAffinity])
async def read_user_pets(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户的宠物好感度列表
    """
    return current_user.pet_affinities

@router.get("/me/achievements", response_model=list[schemas.UserAchievement])
async def read_user_achievements(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户的成就列表
    """
    return current_user.achievements