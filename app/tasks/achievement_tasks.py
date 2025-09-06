# tasks/achievement_tasks.py
"""
成就相关异步任务
处理成就检查和解锁的异步任务
"""

from celery import shared_task
import logging

from database import SessionLocal
from app import crud
from app.services.achievement_service import AchievementService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def check_achievements_hourly(self):
    """
    每小时检查所有用户的成就
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始执行每小时成就检查任务")

        # 获取所有活跃用户
        users = crud.user.get_active_users(db)
        logger.info(f"需要检查 {len(users)} 个活跃用户的成就")

        achievement_service = AchievementService(db)
        newly_unlocked_count = 0

        for user in users:
            try:
                # 检查每个用户的成就
                newly_unlocked = achievement_service.check_all_achievements(user.id)
                newly_unlocked_count += len(newly_unlocked)

                # 记录新解锁的成就
                for achievement in newly_unlocked:
                    logger.info(f"用户 {user.id} 解锁了新成就: {achievement.achievement.name}")

                    # 发送成就解锁通知（异步）
                    send_achievement_notification.delay(user.id, achievement.achievement_id)

            except Exception as e:
                logger.error(f"检查用户 {user.id} 成就时出错: {str(e)}")
                # 继续处理其他用户，不中断整个任务

        db.commit()
        logger.info(f"成就检查完成，共解锁 {newly_unlocked_count} 个新成就")

    except Exception as e:
        logger.error(f"成就检查任务失败: {str(e)}")
        # 重试任务
        self.retry(exc=e, countdown=300)  # 5分钟后重试
    finally:
        db.close()


@shared_task
def check_daily_streak_achievements():
    """
    每天检查连续任务成就（如连续打卡）
    这是一个周期性任务，由 Celery Beat 调度
    """
    db = SessionLocal()
    try:
        logger.info("开始执行每日连续成就检查任务")

        # 获取所有需要检查连续完成的成就
        streak_achievements = crud.achievement.get_by_condition_type(db, "streak")
        logger.info(f"需要检查 {len(streak_achievements)} 个连续成就")

        achievement_service = AchievementService(db)
        newly_unlocked_count = 0

        for achievement in streak_achievements:
            # 获取所有未解锁此成就的用户
            users_without_achievement = crud.user.get_users_without_achievement(
                db, achievement_id=achievement.id
            )
            logger.info(f"成就 '{achievement.name}' 有 {len(users_without_achievement)} 个未解锁用户")

            for user in users_without_achievement:
                try:
                    # 检查用户是否达成成就
                    progress = achievement_service.calculate_achievement_progress(user.id, achievement)

                    # 如果成就达成，解锁成就
                    if progress.get('completed', False):
                        user_achievement = achievement_service.unlock_achievement(
                            user.id, achievement.id, progress
                        )
                        newly_unlocked_count += 1
                        logger.info(f"用户 {user.id} 解锁了连续成就: {achievement.name}")

                        # 发送成就解锁通知（异步）
                        send_achievement_notification.delay(user.id, achievement.id)

                except Exception as e:
                    logger.error(f"检查用户 {user.id} 的连续成就时出错: {str(e)}")
                    # 继续处理其他用户，不中断整个任务

        db.commit()
        logger.info(f"连续成就检查完成，共解锁 {newly_unlocked_count} 个新成就")

    except Exception as e:
        logger.error(f"连续成就检查任务失败: {str(e)}")
    finally:
        db.close()


@shared_task
def check_user_achievements_task(user_id: int):
    """
    检查特定用户的成就
    这是一个即时任务，由其他操作触发（如完成任务后）

    Args:
        user_id: 用户ID
    """
    db = SessionLocal()
    try:
        logger.info(f"开始检查用户 {user_id} 的成就")

        achievement_service = AchievementService(db)
        newly_unlocked = achievement_service.check_all_achievements(user_id)

        db.commit()

        # 记录新解锁的成就
        for achievement in newly_unlocked:
            logger.info(f"用户 {user_id} 解锁了新成就: {achievement.achievement.name}")

            # 发送成就解锁通知（异步）
            send_achievement_notification.delay(user_id, achievement.achievement_id)

        logger.info(f"用户 {user_id} 的成就检查完成，共解锁 {len(newly_unlocked)} 个新成就")

    except Exception as e:
        logger.error(f"检查用户 {user_id} 成就时出错: {str(e)}")
    finally:
        db.close()


@shared_task
def check_achievements_after_task_completion(user_id: int, task_id: int):
    """
    完成任务后检查成就
    这是一个即时任务，由完成任务操作触发

    Args:
        user_id: 用户ID
        task_id: 任务ID
    """
    db = SessionLocal()
    try:
        logger.info(f"用户 {user_id} 完成任务 {task_id} 后检查成就")

        achievement_service = AchievementService(db)
        newly_unlocked = achievement_service.check_achievements_after_task(user_id, task_id)

        db.commit()

        # 记录新解锁的成就
        for achievement in newly_unlocked:
            logger.info(f"用户 {user_id} 完成任务后解锁了新成就: {achievement.achievement.name}")

            # 发送成就解锁通知（异步）
            send_achievement_notification.delay(user_id, achievement.achievement_id)

        logger.info(f"用户 {user_id} 完成任务后的成就检查完成，共解锁 {len(newly_unlocked)} 个新成就")

    except Exception as e:
        logger.error(f"完成任务后检查用户 {user_id} 成就时出错: {str(e)}")
    finally:
        db.close()