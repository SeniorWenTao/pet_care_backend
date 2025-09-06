# app/api/endpoints/pets.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.api.dependencies import get_db, get_current_user
from app import crud
import schemas
import models

router = APIRouter()


@router.get("/", response_model=List[schemas.Pet])
async def read_pets(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """
    获取所有宠物列表
    """
    pets = crud.pet.get_multi(db, skip=skip, limit=limit)
    return pets


@router.get("/{pet_id}", response_model=schemas.Pet)
async def read_pet(
        pet_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """
    根据ID获取宠物信息
    """
    pet = crud.pet.get(db, id=pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    return pet


@router.get("/{pet_id}/affinity", response_model=schemas.PetAffinity)
async def read_pet_affinity(
        pet_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    """
    获取当前用户与指定宠物的好感度
    """
    affinity = crud.pet_affinity.get_by_user_and_pet(
        db, user_id=current_user.id, pet_id=pet_id
    )
    if not affinity:
        # 如果不存在好感度记录，创建一个
        affinity_in = schemas.PetAffinityCreate(
            user_id=current_user.id,
            pet_id=pet_id,
            affinity_value=0.0
        )
        affinity = crud.pet_affinity.create(db, obj_in=affinity_in)

    return affinity