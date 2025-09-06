# services/wechat_service.py
"""
微信相关服务
处理微信小程序集成和微信API调用的业务逻辑
"""

from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
import requests
import json
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class WeChatService:
    """
    微信服务类
    处理微信小程序集成和微信API调用的业务逻辑
    """

    def __init__(self, db: Session = None):
        """
        初始化微信服务

        Args:
            db: 数据库会话（可选）
        """
        self.db = db
        self.app_id = settings.WECHAT_APP_ID
        self.app_secret = settings.WECHAT_APP_SECRET

    def get_session_info(self, code: str) -> Dict[str, Any]:
        """
        获取微信小程序会话信息

        Args:
            code: 微信登录code

        Returns:
            会话信息字典

        Raises:
            ValueError: 如果获取会话信息失败
        """
        # 构建请求URL
        url = f"https://api.weixin.qq.com/sns/jscode2session?appid={self.app_id}&secret={self.app_secret}&js_code={code}&grant_type=authorization_code"

        try:
            # 向微信服务器发送请求
            response = requests.get(url, timeout=10)
            data = response.json()

            # 检查响应
            if "errcode" in data and data["errcode"] != 0:
                error_msg = data.get("errmsg", "未知错误")
                logger.error(f"微信会话验证失败: {error_msg}")
                raise ValueError(f"微信会话验证失败: {error_msg}")

            # 返回会话信息
            return {
                "openid": data.get("openid"),
                "session_key": data.get("session_key"),
                "unionid": data.get("unionid")
            }

        except requests.exceptions.Timeout:
            logger.error("微信会话验证请求超时")
            raise ValueError("微信服务器请求超时")
        except requests.exceptions.RequestException as e:
            logger.error(f"微信会话验证网络错误: {str(e)}")
            raise ValueError("无法连接到微信服务器")
        except json.JSONDecodeError:
            logger.error("微信会话验证响应解析失败")
            raise ValueError("微信服务器响应格式错误")

    def get_access_token(self) -> Optional[str]:
        """
        获取微信小程序全局访问令牌

        Returns:
            访问令牌或None
        """
        # 检查缓存中是否有有效的访问令牌
        from app.utils.cache_utils import CacheManager
        cache = CacheManager()

        access_token = cache.get("wechat_access_token")
        if access_token:
            return access_token

        # 如果没有有效的访问令牌，从微信服务器获取
        url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.app_id}&secret={self.app_secret}"

        try:
            response = requests.get(url, timeout=10)
            data = response.json()

            if "errcode" in data and data["errcode"] != 0:
                error_msg = data.get("errmsg", "未知错误")
                logger.error(f"获取微信访问令牌失败: {error_msg}")
                return None

            access_token = data.get("access_token")
            expires_in = data.get("expires_in", 7200)

            # 缓存访问令牌（提前5分钟过期）
            cache.set("wechat_access_token", access_token, expires_in - 300)

            return access_token

        except Exception as e:
            logger.error(f"获取微信访问令牌失败: {str(e)}")
            return None

    def send_template_message(self, openid: str, template_id: str, data: Dict[str, Any],
                              page: str = None, emphasis_keyword: str = None) -> bool:
        """
        发送微信模板消息

        Args:
            openid: 用户openid
            template_id: 模板ID
            data: 模板数据
            page: 小程序页面路径（可选）
            emphasis_keyword: 放大关键词（可选）

        Returns:
            是否发送成功
        """
        access_token = self.get_access_token()
        if not access_token:
            logger.error("发送模板消息失败: 无法获取访问令牌")
            return False

        url = f"https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token={access_token}"

        # 构建请求数据
        request_data = {
            "touser": openid,
            "template_id": template_id,
            "data": data
        }

        if page:
            request_data["page"] = page

        if emphasis_keyword:
            request_data["emphasis_keyword"] = emphasis_keyword

        try:
            response = requests.post(url, json=request_data, timeout=10)
            result = response.json()

            if result.get("errcode") == 0:
                logger.info(f"微信模板消息发送成功: {openid}")
                return True
            else:
                error_msg = result.get("errmsg", "未知错误")
                logger.error(f"微信模板消息发送失败: {error_msg}")
                return False

        except Exception as e:
            logger.error(f"微信模板消息发送失败: {str(e)}")
            return False

    def create_qrcode(self, path: str, width: int = 430) -> Optional[bytes]:
        """
        创建小程序二维码

        Args:
            path: 小程序页面路径
            width: 二维码宽度（默认430px）

        Returns:
            二维码图片数据或None
        """
        access_token = self.get_access_token()
        if not access_token:
            logger.error("创建二维码失败: 无法获取访问令牌")
            return None

        url = f"https://api.weixin.qq.com/wxa/getwxacode?access_token={access_token}"

        request_data = {
            "path": path,
            "width": width
        }

        try:
            response = requests.post(url, json=request_data, timeout=10)

            # 检查响应内容类型
            content_type = response.headers.get("content-type", "")

            if "application/json" in content_type:
                # 如果返回JSON，说明出错
                result = response.json()
                error_msg = result.get("errmsg", "未知错误")
                logger.error(f"创建二维码失败: {error_msg}")
                return None
            else:
                # 返回图片数据
                return response.content

        except Exception as e:
            logger.error(f"创建二维码失败: {str(e)}")
            return None

    def decrypt_user_info(self, encrypted_data: str, iv: str, session_key: str) -> Optional[Dict[str, Any]]:
        """
        解密用户信息

        Args:
            encrypted_data: 加密的用户信息
            iv: 加密算法的初始向量
            session_key: 会话密钥

        Returns:
            解密后的用户信息或None
        """
        try:
            from Crypto.Cipher import AES
            import base64
            import json

            # Base64解码
            encrypted_data = base64.b64decode(encrypted_data)
            iv = base64.b64decode(iv)
            session_key = base64.b64decode(session_key)

            # 解密
            cipher = AES.new(session_key, AES.MODE_CBC, iv)
            decrypted = cipher.decrypt(encrypted_data)

            # 去除填充
            padding = decrypted[-1]
            decrypted = decrypted[:-padding]

            # 解析JSON
            user_info = json.loads(decrypted.decode('utf-8'))

            # 验证水印
            watermark = user_info.get("watermark", {})
            if watermark.get("appid") != self.app_id:
                logger.error("解密用户信息失败: appid不匹配")
                return None

            return user_info

        except Exception as e:
            logger.error(f"解密用户信息失败: {str(e)}")
            return None