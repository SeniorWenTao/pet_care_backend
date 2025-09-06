# tasks/notification_tasks.py
"""
通知相关异步任务
处理用户通知和消息推送的异步任务
"""

from celery import shared_task
from datetime import datetime
import logging

from database import SessionLocal
from app import crud
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


@shared_task
def send_weekly_reports():
    """
    发送每周报告给所有用户
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始发送每周报告")

        # 获取所有活跃用户
        users = crud.user.get_active_users(db)
        logger.info(f"需要向 {len(users)} 个活跃用户发送周报")

        notification_service = NotificationService(db)
        success_count = 0
        failure_count = 0

        for user in users:
            try:
                # 发送周报
                success = notification_service.send_weekly_report(user.id)
                if success:
                    success_count += 1
                    logger.info(f"成功向用户 {user.id} 发送周报")
                else:
                    failure_count += 1
                    logger.error(f"向用户 {user.id} 发送周报失败")

            except Exception as e:
                failure_count += 1
                logger.error(f"向用户 {user.id} 发送周报时出错: {str(e)}")
                # 继续处理其他用户，不中断整个任务

        logger.info(f"周报发送完成，成功: {success_count}, 失败: {failure_count}")

    except Exception as e:
        logger.error(f"发送周报任务失败: {str(e)}")
    finally:
        db.close()


@shared_task
def send_monthly_reports():
    """
    发送每月报告给所有用户
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始发送每月报告")

        # 获取所有活跃用户
        users = crud.user.get_active_users(db)
        logger.info(f"需要向 {len(users)} 个活跃用户发送月报")

        notification_service = NotificationService(db)
        success_count = 0
        failure_count = 0

        for user in users:
            try:
                # 发送月报
                success = notification_service.send_monthly_report(user.id)
                if success:
                    success_count += 1
                    logger.info(f"成功向用户 {user.id} 发送月报")
                else:
                    failure_count += 1
                    logger.error(f"向用户 {user.id} 发送月报失败")

            except Exception as e:
                failure_count += 1
                logger.error(f"向用户 {user.id} 发送月报时出错: {str(e)}")
                # 继续处理其他用户，不中断整个任务

        logger.info(f"月报发送完成，成功: {success_count}, 失败: {failure_count}")

    except Exception as e:
        logger.error(f"发送月报任务失败: {str(e)}")
    finally:
        db.close()


@shared_task
def check_task_reminders():
    """
    检查需要提醒的任务
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始检查需要提醒的任务")

        # 获取所有活跃用户
        users = crud.user.get_active_users(db)
        logger.info(f"需要为 {len(users)} 个活跃用户检查任务提醒")

        notification_service = NotificationService(db)
        reminder_count = 0

        for user in users:
            try:
                # 获取用户今天未完成的任务
                today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

                # 获取用户的所有任务
                from app.crud import task as crud_task
                tasks = crud_task.get_multi(db)

                for task in tasks:
                    if not task.is_active:
                        continue

                    # 检查用户今天是否已完成该任务
                    completed_today = crud.task_completion.get_recent_completion(
                        db, user_id=user.id, task_id=task.id, after_date=today_start
                    )

                    # 如果今天还没完成，发送提醒
                    if not completed_today:
                        # 检查任务是否应该在今天完成
                        from app.utils.frequency_utils import can_complete_task

                        task_config = {
                            "frequency_type": task.frequency_type,
                            "frequency_config": task.frequency_config or {}
                        }

                        if can_complete_task(task_config):
                            # 发送任务提醒
                            success = notification_service.send_task_reminder(user.id, task.id)
                            if success:
                                reminder_count += 1
                                logger.info(f"向用户 {user.id} 发送任务 {task.id} 提醒")

            except Exception as e:
                logger.error(f"为用户 {user.id} 检查任务提醒时出错: {str(e)}")
                # 继续处理其他用户，不中断整个任务

        logger.info(f"任务提醒检查完成，共发送 {reminder_count} 个提醒")

    except Exception as e:
        logger.error(f"检查任务提醒失败: {str(e)}")
    finally:
        db.close()


@shared_task
def send_achievement_notification(user_id: int, achievement_id: int):
    """
    发送成就解锁通知给特定用户
    这是一个即时任务，由成就解锁操作触发

    Args:
        user_id: 用户ID
        achievement_id: 成就ID
    """
    db = SessionLocal()
    try:
        logger.info(f"开始向用户 {user_id} 发送成就 {achievement_id} 解锁通知")

        notification_service = NotificationService(db)
        success = notification_service.send_achievement_notification(user_id, achievement_id)

        if success:
            logger.info(f"成功向用户 {user_id} 发送成就 {achievement_id} 解锁通知")
        else:
            logger.error(f"向用户 {user_id} 发送成就 {achievement_id} 解锁通知失败")

    except Exception as e:
        logger.error(f"发送成就通知时出错: {str(e)}")
    finally:
        db.close()


@shared_task
def send_birthday_greetings():
    """
    发送生日祝福给用户
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始发送生日祝福")

        # 这里实现生日祝福发送逻辑
        # 在实际应用中，可能需要根据用户的生日信息发送祝福

        # 示例：获取今天过生日的用户
        # today = datetime.now().date()
        # birthday_users = db.query(User).filter(
        #     func.month(User.birthday) == today.month,
        #     func.day(User.birthday) == today.day
        # ).all()
        #
        # for user in birthday_users:
        #     # 发送生日祝福
        #     notification_service.send_birthday_greeting(user.id)

        logger.info("生日祝福功能尚未实现")

    except Exception as e:
        logger.error(f"发送生日祝福时出错: {str(e)}")
    finally:
        db.close()