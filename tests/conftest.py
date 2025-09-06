# tests/conftest.py
"""
测试配置和fixture
提供测试所需的配置和共享fixture
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db
from app.core.security import create_access_token

# 使用SQLite内存数据库进行测试
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建测试表
Base.metadata.create_all(bind=engine)


def override_get_db():
    """
    重写get_db依赖项，使用测试数据库
    """
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# 重写应用依赖项
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module")
def client():
    """
    创建测试客户端fixture
    """
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="function")
def db_session():
    """
    创建数据库会话fixture
    """
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # 清空所有表数据
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(table.delete())
        db.commit()


@pytest.fixture(scope="function")
def test_user(db_session):
    """
    创建测试用户fixture
    """
    from app.crud.user import user as crud_user
    from schemas import UserCreate

    user_data = UserCreate(
        openid="test_openid_123",
        nickname="测试用户",
        avatar_url="https://example.com/avatar.jpg"
    )

    user = crud_user.create(db_session, obj_in=user_data)
    return user


@pytest.fixture(scope="function")
def test_pet(db_session):
    """
    创建测试宠物fixture
    """
    from app.crud.pet import pet as crud_pet
    from schemas import PetCreate

    pet_data = PetCreate(
        name="测试宠物",
        description="这是一个测试宠物",
        image_url="https://example.com/pet.jpg"
    )

    pet = crud_pet.create(db_session, obj_in=pet_data)
    return pet


@pytest.fixture(scope="function")
def test_task(db_session, test_pet):
    """
    创建测试任务fixture
    """
    from app.crud.task import task as crud_task
    from schemas import TaskCreate
    from models import FrequencyType

    task_data = TaskCreate(
        pet_id=test_pet.id,
        name="测试任务",
        description="这是一个测试任务",
        affinity_reward=1.0,
        frequency_type=FrequencyType.DAILY,
        frequency_config={"times_per_day": 1}
    )

    task = crud_task.create(db_session, obj_in=task_data)
    return task


@pytest.fixture(scope="function")
def test_achievement(db_session):
    """
    创建测试成就fixture
    """
    from app.crud.achievement import achievement as crud_achievement
    from schemas import AchievementCreate

    achievement_data = AchievementCreate(
        name="测试成就",
        description="这是一个测试成就",
        image_url="https://example.com/badge.jpg",
        condition_type="total_completions",
        condition_config={"task_name": "测试任务", "count": 5},
        reward_type="badge",
        reward_config={"title": "测试成就者"}
    )

    achievement = crud_achievement.create(db_session, obj_in=achievement_data)
    return achievement


@pytest.fixture(scope="function")
def user_auth_headers(test_user):
    """
    创建用户认证头fixture
    """
    access_token = create_access_token(data={"sub": test_user.openid})
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture(scope="function")
def admin_auth_headers(test_user, db_session):
    """
    创建管理员认证头fixture
    """
    # 将测试用户设置为管理员
    test_user.is_admin = True
    db_session.add(test_user)
    db_session.commit()

    access_token = create_access_token(data={"sub": test_user.openid})
    return {"Authorization": f"Bearer {access_token}"}