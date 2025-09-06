# app/api/endpoints/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core import security
from app import crud
import schemas

router = APIRouter()


@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    """
    OAuth2兼容的令牌登录，获取访问令牌
    """
    # 微信小程序登录逻辑
    # 这里简化处理，实际应根据微信小程序登录流程实现
    user = crud.user.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 创建访问令牌
    access_token = security.create_access_token(
        data={"sub": user.openid}
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/wechat-login", response_model=schemas.Token)
async def wechat_login(
        code: str,
        db: Session = Depends(get_db)
):
    """
    微信小程序登录
    """
    # 实现微信小程序登录逻辑
    # 1. 使用code向微信服务器获取openid和session_key
    # 2. 检查用户是否存在，不存在则创建
    # 3. 返回JWT令牌

    # 这里简化实现，实际应调用微信API
    try:
        # 模拟获取openid
        openid = f"mock_openid_{code}"

        # 获取或创建用户
        user = crud.user.get_by_openid(db, openid=openid)
        if not user:
            # 创建新用户
            user_in = schemas.UserCreate(openid=openid)
            user = crud.user.create(db, obj_in=user_in)

        # 创建访问令牌
        access_token = security.create_access_token(
            data={"sub": user.openid}
        )

        return {"access_token": access_token, "token_type": "bearer"}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"微信登录失败: {str(e)}"
        )


@router.post("/refresh-token", response_model=schemas.Token)
async def refresh_token(
        current_user: schemas.User = Depends(security.get_current_user)
):
    """
    刷新访问令牌
    """
    access_token = security.create_access_token(
        data={"sub": current_user.openid}
    )
    return {"access_token": access_token, "token_type": "bearer"}