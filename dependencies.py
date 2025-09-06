# app/dependencies.py
"""
应用级别的依赖项
这些依赖项可以在整个应用中使用，不限于API路由
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Generator
import logging

from database import SessionLocal

logger = logging.getLogger(__name__)


# 数据库依赖项
def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话依赖项
    使用生成器确保每个请求结束后正确关闭会话
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 配置依赖项
def get_settings():
    """
    获取应用配置依赖项
    """
    from app.core.config import settings
    return settings


# Redis连接依赖项
def get_redis():
    """
    获取Redis连接依赖项
    """
    import redis
    from app.core.config import settings

    try:
        redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True
        )
        # 测试连接
        redis_client.ping()
        return redis_client
    except Exception as e:
        logger.error(f"Redis连接失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="缓存服务不可用"
        )


# 缓存依赖项
def get_cache(redis_client=Depends(get_redis)):
    """
    获取缓存实例依赖项
    """
    from app.utils.cache_utils import CacheManager
    return CacheManager(redis_client)


# 文件存储依赖项
def get_file_storage():
    """
    获取文件存储依赖项
    可以根据配置返回本地存储或云存储
    """
    from app.utils.storage import FileStorage
    from app.core.config import settings

    # 根据配置选择存储后端
    if settings.FILE_STORAGE_BACKEND == "local":
        from app.utils.storage import LocalStorage
        return LocalStorage(base_path=settings.FILE_STORAGE_PATH)
    elif settings.FILE_STORAGE_BACKEND == "s3":
        from app.utils.storage import S3Storage
        return S3Storage(
            bucket_name=settings.S3_BUCKET_NAME,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
    else:
        # 默认使用本地存储
        from app.utils.storage import LocalStorage
        return LocalStorage(base_path=settings.FILE_STORAGE_PATH)


# 邮件服务依赖项
def get_email_service():
    """
    获取邮件服务依赖项
    """
    from app.services.email_service import EmailService
    from app.core.config import settings

    return EmailService(
        smtp_server=settings.SMTP_SERVER,
        smtp_port=settings.SMTP_PORT,
        smtp_username=settings.SMTP_USERNAME,
        smtp_password=settings.SMTP_PASSWORD,
        from_email=settings.FROM_EMAIL
    )


# 微信服务依赖项
def get_wechat_service():
    """
    获取微信服务依赖项
    """
    from app.services.wechat_service import WeChatService
    from app.core.config import settings

    return WeChatService(
        app_id=settings.WECHAT_APP_ID,
        app_secret=settings.WECHAT_APP_SECRET
    )


# 任务服务依赖项
def get_task_service(db: Session = Depends(get_db)):
    """
    获取任务服务依赖项
    """
    from app.services.task_service import TaskService
    return TaskService(db)


# 成就服务依赖项
def get_achievement_service(db: Session = Depends(get_db)):
    """
    获取成就服务依赖项
    """
    from app.services.achievement_service import AchievementService
    return AchievementService(db)


# 统计服务依赖项
def get_stats_service(db: Session = Depends(get_db)):
    """
    获取统计服务依赖项
    """
    from app.services.stats_service import StatsService
    return StatsService(db)


# 认证服务依赖项
def get_auth_service(db: Session = Depends(get_db)):
    """
    获取认证服务依赖项
    """
    from app.services.auth_service import AuthService
    return AuthService(db)


# 限流器依赖项
def get_rate_limiter(redis_client=Depends(get_redis)):
    """
    获取速率限制器依赖项
    """
    from app.utils.rate_limiter import RateLimiter
    return RateLimiter(redis_client)


# 验证码服务依赖项
def get_captcha_service(redis_client=Depends(get_redis)):
    """
    获取验证码服务依赖项
    """
    from app.services.captcha_service import CaptchaService
    return CaptchaService(redis_client)


# 日志记录器依赖项
def get_logger(name: str = "app"):
    """
    获取日志记录器依赖项
    """
    import logging
    logger = logging.getLogger(name)
    return logger


# 事件发布器依赖项
def get_event_publisher():
    """
    获取事件发布器依赖项
    用于发布领域事件
    """
    from app.utils.event_publisher import EventPublisher
    return EventPublisher()


# 领域事件处理器依赖项
def get_event_handlers():
    """
    获取领域事件处理器依赖项
    """
    from app.handlers import event_handlers
    return event_handlers


# 定时任务调度器依赖项
def get_scheduler():
    """
    获取定时任务调度器依赖项
    """
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
    from app.core.config import settings

    jobstores = {
        'default': SQLAlchemyJobStore(url=settings.SQLALCHEMY_DATABASE_URI)
    }

    scheduler = BackgroundScheduler(jobstores=jobstores)
    return scheduler


# 健康检查依赖项
def get_health_checker():
    """
    获取健康检查器依赖项
    """
    from app.utils.health_check import HealthChecker
    from app.core.config import settings

    return HealthChecker(
        db_url=settings.SQLALCHEMY_DATABASE_URI,
        redis_url=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
    )