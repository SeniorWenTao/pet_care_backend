# tasks/cleanup_tasks.py
"""
清理相关异步任务
处理数据清理和维护的异步任务
"""

from celery import shared_task
from datetime import datetime, timedelta
import logging

from database import SessionLocal
from app import crud

logger = logging.getLogger(__name__)


@shared_task
def cleanup_old_task_completions(days_to_keep: int = 365):
    """
    清理超过指定天数的任务完成记录
    这是一个周期性任务，由 Celery Beat 调度

    Args:
        days_to_keep: 保留数据的天数
    """
    db = SessionLocal()
    try:
        logger.info(f"开始清理超过 {days_to_keep} 天的任务完成记录")

        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        deleted_count = crud.task_completion.delete_older_than(db, cutoff_date=cutoff_date)

        logger.info(f"清理了 {deleted_count} 条超过 {days_to_keep} 天的任务完成记录")

    except Exception as e:
        logger.error(f"清理任务完成记录时出错: {str(e)}")
    finally:
        db.close()


@shared_task
def cleanup_inactive_users(days_inactive: int = 180):
    """
    清理长时间未活动的用户
    这是一个周期性任务，由 Celery Beat 调度

    Args:
        days_inactive: 不活跃天数阈值
    """
    db = SessionLocal()
    try:
        logger.info(f"开始清理超过 {days_inactive} 天未活动的用户")

        cutoff_date = datetime.now() - timedelta(days=days_inactive)
        deactivated_count = crud.user.deactivate_inactive_users(db, cutoff_date=cutoff_date)

        logger.info(f"已停用 {deactivated_count} 个超过 {days_inactive} 天未活动的用户")

    except Exception as e:
        logger.error(f"清理非活跃用户时出错: {str(e)}")
    finally:
        db.close()


@shared_task
def cleanup_expired_sessions():
    """
    清理过期的用户会话
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始清理过期的用户会话")

        # 这里实现会话清理逻辑
        # 在实际应用中，可能需要清理Redis中的会话数据或数据库中的会话记录

        # 示例：清理超过30天未更新的会话
        from app.utils.cache_utils import CacheManager
        cache = CacheManager()

        # 获取所有会话键（假设会话键以"session:"开头）
        session_keys = cache.keys("session:*")
        expired_count = 0

        for key in session_keys:
            # 检查会话最后活动时间
            last_activity = cache.get(f"{key}:last_activity")
            if last_activity:
                last_activity_date = datetime.fromisoformat(last_activity)
                if (datetime.now() - last_activity_date).days > 30:
                    # 删除过期会话
                    cache.delete(key)
                    cache.delete(f"{key}:last_activity")
                    expired_count += 1

        logger.info(f"清理了 {expired_count} 个过期的用户会话")

    except Exception as e:
        logger.error(f"清理过期会话时出错: {str(e)}")
    finally:
        db.close()


@shared_task
def cleanup_old_notifications(days_to_keep: int = 90):
    """
    清理过期的通知记录
    这是一个周期性任务，由 Celery Beat 调度

    Args:
        days_to_keep: 保留通知的天数
    """
    db = SessionLocal()
    try:
        logger.info(f"开始清理超过 {days_to_keep} 天的通知记录")

        # 这里实现通知清理逻辑
        # 在实际应用中，可能需要清理数据库中的通知记录

        # 示例：假设有一个Notification模型
        # cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        # deleted_count = db.query(Notification).filter(Notification.created_at < cutoff_date).delete()
        # db.commit()

        # logger.info(f"清理了 {deleted_count} 条超过 {days_to_keep} 天的通知记录")
        logger.info("通知清理功能尚未实现")

    except Exception as e:
        logger.error(f"清理过期通知时出错: {str(e)}")
    finally:
        db.close()


@shared_task
def backup_database():
    """
    备份数据库
    这是一个周期性任务，由 Celery Beat 调度
    """
    try:
        logger.info("开始备份数据库")

        # 这里实现数据库备份逻辑
        # 在实际应用中，可能需要使用mysqldump或其他备份工具

        # 示例：使用mysqldump备份MySQL数据库
        # import subprocess
        # from app.core.config import settings
        #
        # backup_file = f"/backups/pet_care_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
        #
        # command = [
        #     "mysqldump",
        #     "-h", settings.MYSQL_SERVER,
        #     "-u", settings.MYSQL_USER,
        #     f"-p{settings.MYSQL_PASSWORD}",
        #     settings.MYSQL_DB,
        #     "--result-file", backup_file
        # ]
        #
        # result = subprocess.run(command, capture_output=True, text=True)
        #
        # if result.returncode == 0:
        #     logger.info(f"数据库备份成功: {backup_file}")
        # else:
        #     logger.error(f"数据库备份失败: {result.stderr}")

        logger.info("数据库备份功能尚未实现")

    except Exception as e:
        logger.error(f"数据库备份失败: {str(e)}")