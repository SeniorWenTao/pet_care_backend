# app/core/celery_app.py
from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# 创建 Celery 应用实例
celery_app = Celery(
    "pet_care_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.achievement_tasks",
        "app.tasks.cleanup_tasks",
        "app.tasks.notification_tasks"
    ]
)

# Celery 配置
celery_app.conf.update(
    # 任务序列化格式
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',

    # 时区设置
    timezone='Asia/Shanghai',
    enable_utc=True,

    # 任务结果过期时间（秒）
    result_expires=3600,

    # Worker 配置
    worker_prefetch_multiplier=1,  # 每个 worker 预取任务数量
    worker_max_tasks_per_child=100,  # 每个 worker 子进程执行的最大任务数

    # 任务执行超时时间
    task_time_limit=300,  # 5分钟
    task_soft_time_limit=240,  # 4分钟

    # 任务重试配置
    task_acks_late=True,  # 任务完成后才确认
    task_reject_on_worker_lost=True,  # Worker 丢失时拒绝任务

    # 任务路由
    task_routes={
        'app.tasks.achievement_tasks.*': {'queue': 'achievements'},
        'app.tasks.cleanup_tasks.*': {'queue': 'cleanup'},
        'app.tasks.notification_tasks.*': {'queue': 'notifications'},
    },

    # 定时任务配置
    beat_schedule={
        # 每小时检查一次成就
        'check-achievements-hourly': {
            'task': 'app.tasks.achievement_tasks.check_achievements_hourly',
            'schedule': crontab(minute=0),  # 每小时的第0分钟执行
            'options': {'queue': 'achievements'}
        },

        # 每天凌晨检查连续任务成就
        'check-daily-streak-achievements': {
            'task': 'app.tasks.achievement_tasks.check_daily_streak_achievements',
            'schedule': crontab(hour=2, minute=0),  # 每天凌晨2点执行
            'options': {'queue': 'achievements'}
        },

        # 每天清理过期数据
        'cleanup-old-data': {
            'task': 'app.tasks.cleanup_tasks.cleanup_old_task_completions',
            'schedule': crontab(hour=3, minute=0),  # 每天凌晨3点执行
            'kwargs': {'days_to_keep': 365},  # 保留一年的数据
            'options': {'queue': 'cleanup'}
        },

        # 每周一凌晨发送周报
        'send-weekly-reports': {
            'task': 'app.tasks.notification_tasks.send_weekly_reports',
            'schedule': crontab(day_of_week=1, hour=6, minute=0),  # 每周一早上6点
            'options': {'queue': 'notifications'}
        },

        # 每月1号凌晨发送月报
        'send-monthly-reports': {
            'task': 'app.tasks.notification_tasks.send_monthly_reports',
            'schedule': crontab(day_of_month=1, hour=6, minute=0),  # 每月1号早上6点
            'options': {'queue': 'notifications'}
        },

        # 每5分钟检查一次需要提醒的任务
        'check-task-reminders': {
            'task': 'app.tasks.notification_tasks.check_task_reminders',
            'schedule': crontab(minute='*/5'),  # 每5分钟执行一次
            'options': {'queue': 'notifications'}
        }
    },

    # 任务序列化器配置
    task_serializer='json',
    result_serializer='json',
    accept_content=['json'],

    # Redis 作为 broker 的配置
    redis_max_connections=20,
    broker_transport_options={
        'visibility_timeout': 3600,  # 1小时
        'fanout_prefix': True,
        'fanout_patterns': True,
        'socket_keepalive': True,
        'socket_timeout': 30,
    }
)


# 自定义任务基类（可选）
class BaseTask(celery_app.Task):
    """自定义任务基类，提供通用功能"""

    abstract = True  # 这是一个抽象基类，不会注册为实际任务

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """任务失败时的回调"""
        # 这里可以记录日志、发送通知等
        print(f'Task {task_id} failed: {exc}')
        # 在实际应用中，应该使用日志系统记录错误
        # logger.error(f'Task {task_id} failed: {exc}', exc_info=einfo)

    def on_success(self, retval, task_id, args, kwargs):
        """任务成功时的回调"""
        # 这里可以记录日志等
        print(f'Task {task_id} succeeded: {retval}')
        # logger.info(f'Task {task_id} succeeded: {retval}')


# 如果需要在任务中使用数据库，可以添加数据库会话管理
# 注意：Celery worker 中需要小心处理数据库连接
def get_db_session():
    """获取数据库会话（在任务中需要时使用）"""
    from database import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 任务结果后端配置
if settings.CELERY_RESULT_BACKEND.startswith('redis://'):
    # 配置Redis作为结果后端
    celery_app.conf.update(
        result_backend_transport_options={
            'retry_policy': {
                'timeout': 5.0
            }
        }
    )

# 任务限流配置
celery_app.conf.task_annotations = {
    'app.tasks.achievement_tasks.check_achievements_hourly': {'rate_limit': '10/m'},
    'app.tasks.notification_tasks.send_weekly_reports': {'rate_limit': '1/m'},
    'app.tasks.notification_tasks.send_monthly_reports': {'rate_limit': '1/m'},
}

# 导入任务模块（确保任务被注册）
# 这些导入确保Celery能够发现并注册任务
from app.tasks import achievement_tasks  # noqa
from app.tasks import cleanup_tasks  # noqa
from app.tasks import notification_tasks  # noqa

# 启动Celery应用的主函数
if __name__ == '__main__':
    celery_app.start()