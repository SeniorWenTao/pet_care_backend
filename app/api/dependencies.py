# app/api/dependencies.py
"""
API路由级别的依赖项
这些依赖项专门用于API路由，处理请求级别的认证和验证
"""

from fastapi import Depends, HTTPException, status, Header, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List
import logging

from dependencies import get_db, get_rate_limiter
from app.core import security
from app import crud
import models

logger = logging.getLogger(__name__)


# 认证依赖项
async def get_current_user(
        db: Session = Depends(get_db),
        token: str = Depends(security.oauth2_scheme)
) -> models.User:
    """
    获取当前认证用户依赖项
    """
    try:
        # 验证令牌并获取用户
        user = await security.get_current_user(token, db)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无法验证凭据",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 检查用户是否活跃
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户已被禁用"
            )

        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取当前用户时发生错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无法验证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
        current_user: models.User = Depends(get_current_user)
) -> models.User:
    """
    获取当前活跃用户依赖项
    确保用户账户是活跃状态
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用"
        )
    return current_user


async def get_current_admin_user(
        current_user: models.User = Depends(get_current_user)
) -> models.User:
    """
    获取当前管理员用户依赖项
    确保用户具有管理员权限
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


# 可选用户依赖项（用于某些公开接口）
async def get_optional_user(
        authorization: Optional[str] = Header(None),
        db: Session = Depends(get_db)
) -> Optional[models.User]:
    """
    获取可选用户依赖项
    如果提供了有效的认证令牌，则返回用户，否则返回None
    """
    if not authorization:
        return None

    try:
        # 提取令牌（去掉"Bearer "前缀）
        if authorization.startswith("Bearer "):
            token = authorization[7:]
        else:
            token = authorization

        # 验证令牌并获取用户
        user = await security.get_current_user(token, db)
        return user if user and user.is_active else None
    except Exception:
        return None


# 分页参数依赖项
def get_pagination_params(
        skip: int = Query(0, ge=0, description="跳过多少条记录"),
        limit: int = Query(100, ge=1, le=1000, description="返回多少条记录")
) -> dict:
    """
    获取分页参数依赖项
    限制最大查询数量，防止过度查询
    """
    return {"skip": skip, "limit": limit}


# 时间范围参数依赖项
def get_date_range_params(
        start_date: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
        end_date: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
        days: int = Query(30, ge=1, le=365, description="查询天数（当未指定日期时使用）")
) -> dict:
    """
    获取时间范围参数依赖项
    如果没有提供日期范围，则使用默认天数
    """
    from datetime import datetime, timedelta
    from app.utils.date_utils import parse_date_string

    end_date_obj = datetime.now()

    if start_date:
        start_date_obj = parse_date_string(start_date)
    else:
        start_date_obj = end_date_obj - timedelta(days=days)

    if end_date:
        end_date_obj = parse_date_string(end_date)

    # 确保开始日期不晚于结束日期
    if start_date_obj > end_date_obj:
        start_date_obj, end_date_obj = end_date_obj, start_date_obj

    return {"start_date": start_date_obj, "end_date": end_date_obj}


# 排序参数依赖项
def get_sort_params(
        sort_by: Optional[str] = Query(None, description="排序字段"),
        sort_order: str = Query("asc", description="排序方向 (asc/desc)")
) -> dict:
    """
    获取排序参数依赖项
    """
    valid_orders = ["asc", "desc"]
    if sort_order.lower() not in valid_orders:
        sort_order = "asc"

    return {"sort_by": sort_by, "sort_order": sort_order}


# ID验证依赖项
async def validate_pet_id(
        pet_id: int,
        db: Session = Depends(get_db)
) -> models.Pet:
    """
    验证宠物ID是否存在
    """
    pet = crud.pet.get(db, id=pet_id)
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"宠物ID {pet_id} 不存在"
        )
    if not pet.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"宠物ID {pet_id} 已被禁用"
        )
    return pet


async def validate_task_id(
        task_id: int,
        db: Session = Depends(get_db)
) -> models.Task:
    """
    验证任务ID是否存在
    """
    task = crud.task.get(db, id=task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务ID {task_id} 不存在"
        )
    if not task.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"任务ID {task_id} 已被禁用"
        )
    return task


async def validate_achievement_id(
        achievement_id: int,
        db: Session = Depends(get_db)
) -> models.Achievement:
    """
    验证成就ID是否存在
    """
    achievement = crud.achievement.get(db, id=achievement_id)
    if not achievement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"成就ID {achievement_id} 不存在"
        )
    if not achievement.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"成就ID {achievement_id} 已被禁用"
        )
    return achievement


async def validate_user_id(
        user_id: int,
        db: Session = Depends(get_db)
) -> models.User:
    """
    验证用户ID是否存在（管理员用）
    """
    user = crud.user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户ID {user_id} 不存在"
        )
    return user


# 速率限制依赖项
async def rate_limit(
        request: Request,
        ratelimiter=Depends(get_rate_limiter),
        identifier: Optional[str] = None,
        times: int = 10,
        seconds: int = 60
):
    """
    速率限制依赖项
    """
    # 获取客户端标识符（IP或用户ID）
    if not identifier:
        identifier = request.client.host

    # 检查是否超过限制
    if not ratelimiter.check(identifier, times, seconds):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试",
            headers={"Retry-After": str(seconds)}
        )

    return True


# 微信小程序会话验证依赖项
async def verify_wechat_session(
        code: str,
        db: Session = Depends(get_db)
) -> dict:
    """
    验证微信小程序会话并返回用户信息
    """
    from app.services.wechat_service import WeChatService
    from app.core.config import settings

    wechat_service = WeChatService(
        app_id=settings.WECHAT_APP_ID,
        app_secret=settings.WECHAT_APP_SECRET
    )

    try:
        session_info = await wechat_service.get_session_info(code)
        return session_info
    except Exception as e:
        logger.error(f"微信会话验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"微信会话验证失败: {str(e)}"
        )


# API密钥验证依赖项（用于内部服务调用）
async def validate_api_key(
        x_api_key: Optional[str] = Header(None)
) -> bool:
    """
    验证API密钥（用于内部服务调用）
    """
    from app.core.config import settings

    if not x_api_key or x_api_key != settings.INTERNAL_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的API密钥"
        )

    return True


# 请求ID依赖项（用于分布式追踪）
async def get_request_id(
        x_request_id: Optional[str] = Header(None)
) -> str:
    """
    获取或生成请求ID
    """
    import uuid
    return x_request_id or str(uuid.uuid4())


# 用户代理解析依赖项
async def parse_user_agent(
        user_agent: Optional[str] = Header(None)
) -> dict:
    """
    解析User-Agent头部信息
    """
    from user_agents import parse

    if not user_agent:
        return {
            "browser": "Unknown",
            "os": "Unknown",
            "device": "Unknown",
            "is_mobile": False,
            "is_tablet": False,
            "is_pc": False
        }

    ua = parse(user_agent)

    return {
        "browser": f"{ua.browser.family} {ua.browser.version_string}",
        "os": f"{ua.os.family} {ua.os.version_string}",
        "device": f"{ua.device.family}",
        "is_mobile": ua.is_mobile,
        "is_tablet": ua.is_tablet,
        "is_pc": ua.is_pc
    }


# 内容类型验证依赖项
async def validate_content_type(
        content_type: Optional[str] = Header(None),
        allowed_types: List[str] = ["application/json"]
):
    """
    验证Content-Type头部
    """
    if content_type and content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"不支持的媒体类型: {content_type}. 支持的类型: {', '.join(allowed_types)}"
        )

    return content_type


# 文件上传验证依赖项
async def validate_uploaded_file(
        file,
        max_size: int = 5 * 1024 * 1024,  # 5MB
        allowed_types: List[str] = ["image/jpeg", "image/png", "image/gif"]
):
    """
    验证上传的文件
    """
    # 检查文件大小
    if file.size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件大小不能超过 {max_size // (1024 * 1024)}MB"
        )

    # 检查文件类型
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"不支持的文件类型: {file.content_type}. 支持的类型: {', '.join(allowed_types)}"
        )

    return file