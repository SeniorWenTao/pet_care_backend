# services/auth_service.py
"""
认证相关服务
处理用户认证和授权的业务逻辑
"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import logging

import schemas
import models
from app.crud import user as crud_user
from app.core import security

logger = logging.getLogger(__name__)


class AuthService:
    """
    认证服务类
    处理用户认证和授权的业务逻辑
    """

    def __init__(self, db: Session):
        """
        初始化认证服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def authenticate_user(self, username: str, password: str) -> Optional[models.User]:
        """
        用户认证（用于后台管理）

        Args:
            username: 用户名
            password: 密码

        Returns:
            认证成功的用户或None
        """
        return crud_user.authenticate_user(self.db, username=username, password=password)

    def wechat_login(self, code: str) -> Dict[str, Any]:
        """
        微信小程序登录

        Args:
            code: 微信登录code

        Returns:
            包含用户信息和访问令牌的字典

        Raises:
            ValueError: 如果微信登录失败
        """
        # 获取微信会话信息
        from app.services.wechat_service import WeChatService
        wechat_service = WeChatService(self.db)

        try:
            session_info = wechat_service.get_session_info(code)
            openid = session_info.get("openid")

            if not openid:
                raise ValueError("微信登录失败: 无法获取openid")

            # 获取或创建用户
            user = crud_user.get_by_openid(self.db, openid=openid)
            if not user:
                # 创建新用户
                user_in = schemas.UserCreate(openid=openid)
                user = crud_user.create(self.db, obj_in=user_in)

            # 创建访问令牌
            access_token = security.create_access_token(data={"sub": user.openid})

            return {
                "user": user,
                "access_token": access_token,
                "token_type": "bearer"
            }

        except Exception as e:
            logger.error(f"微信登录失败: {str(e)}")
            raise ValueError(f"微信登录失败: {str(e)}")

    def refresh_token(self, user: models.User) -> Dict[str, Any]:
        """
        刷新访问令牌

        Args:
            user: 用户对象

        Returns:
            包含新访问令牌的字典
        """
        access_token = security.create_access_token(data={"sub": user.openid})

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    def get_current_user(self, token: str) -> Optional[models.User]:
        """
        根据令牌获取当前用户

        Args:
            token: 访问令牌

        Returns:
            用户对象或None
        """
        try:
            user_id = security.verify_token(token)
            if not user_id:
                return None

            return crud_user.get_by_openid(self.db, openid=user_id)
        except Exception as e:
            logger.error(f"获取当前用户失败: {str(e)}")
            return None

    def update_user_profile(self, user_id: int, profile_data: Dict[str, Any]) -> models.User:
        """
        更新用户资料

        Args:
            user_id: 用户ID
            profile_data: 资料数据

        Returns:
            更新后的用户对象
        """
        user = crud_user.get(self.db, id=user_id)
        if not user:
            raise ValueError("用户不存在")

        # 更新用户资料
        return crud_user.update(self.db, db_obj=user, obj_in=profile_data)