# app/api/endpoints/tasks.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.api.dependencies import get_db, get_current_user, get_current_admin_user
from app import crud
import schemas
import models
from app.services import task_service

router = APIRouter()

@router.post("/{task_id}/complete", response_model=schemas.TaskCompletion)
async def complete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    完成任务
    """
    return task_service.complete_task(db, user_id=current_user.id, task_id=task_id)

@router.get("/stats/daily", response_model=List[schemas.DailyCompletionStats])
async def get_daily_task_stats(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取每日任务完成统计
    """
    return task_service.get_user_task_stats(db, user_id=current_user.id, days=days)

@router.get("/{task_id}/chart", response_model=Dict[str, Any])
async def get_task_completion_chart(
    task_id: int,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取任务完成情况图表数据
    """
    return task_service.get_task_completion_chart_data(
        db, user_id=current_user.id, task_id=task_id, days=days
    )

@router.post("/", response_model=schemas.Task)
async def create_task(
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    创建新任务（仅管理员）
    """
    return crud.task.create(db, obj_in=task_in)

@router.get("/", response_model=List[schemas.Task])
async def read_tasks(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    获取所有任务列表
    """
    tasks = crud.task.get_multi(db, skip=skip, limit=limit)
    return tasks

@router.get("/{task_id}", response_model=schemas.Task)
async def read_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    根据ID获取任务信息
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return task

@router.put("/{task_id}", response_model=schemas.Task)
async def update_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    更新任务（仅管理员）
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return crud.task.update(db, db_obj=task, obj_in=task_in)

@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    删除任务（仅管理员）
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    crud.task.remove(db, id=task_id)
    return {"message": "任务删除成功"}