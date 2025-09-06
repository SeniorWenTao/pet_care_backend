# alembic/env.py
"""
Alembic迁移环境配置
"""

import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# 添加项目根目录到Python路径
sys.path.append('../')

# 导入应用配置和模型
from app.core.config import settings
from database import Base

# 从alembic.ini获取配置
config = context.config

# 设置数据库连接URL
config.set_main_option("sqlalchemy.url", settings.SQLALCHEMY_DATABASE_URI)

# 设置目标元数据
target_metadata = Base.metadata

# 设置日志配置
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline():
    """
    在离线模式下运行迁移

    这里配置了context只需要一个URL，不需要Engine，
    尽管这里也需要一个DBAPI，但这里我们不会创建Engine，
    所以不需要可用的DBAPI。

    通过跳过Engine创建，我们甚至不需要DBAPI可用。
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,  # 检测列类型变化
        compare_server_default=True,  # 检测默认值变化
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """
    在在线模式下运行迁移

    在这种情况下，我们需要创建一个Engine并将连接与context关联。
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,  # 检测列类型变化
            compare_server_default=True,  # 检测默认值变化
            render_as_batch=True,  # 支持SQLite的批处理操作
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()