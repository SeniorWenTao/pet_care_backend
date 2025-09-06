# app/api/router.py
from fastapi import APIRouter

from app.api.endpoints import auth, users, pets, tasks, achievements, stats, admin

# 创建主路由
api_router = APIRouter()

# 包含认证路由
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["认证"]
)

# 包含用户路由
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["用户"]
)

# 包含宠物路由
api_router.include_router(
    pets.router,
    prefix="/pets",
    tags=["宠物"]
)

# 包含任务路由
api_router.include_router(
    tasks.router,
    prefix="/tasks",
    tags=["任务"]
)

# 包含成就路由
api_router.include_router(
    achievements.router,
    prefix="/achievements",
    tags=["成就"]
)

# 包含统计路由
api_router.include_router(
    stats.router,
    prefix="/stats",
    tags=["统计"]
)

# 包含管理后台路由 (需要管理员权限)
api_router.include_router(
    admin.router,
    prefix="/admin",
    tags=["管理后台"]
)