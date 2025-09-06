# tests/test_models.py
"""
模型测试
测试数据库模型的功能和关系
"""

import pytest
from sqlalchemy.exc import IntegrityError


def test_user_model(db_session, test_user):
    """
    测试用户模型
    """
    assert test_user.id is not None
    assert test_user.openid == "test_openid_123"
    assert test_user.nickname == "测试用户"
    assert test_user.is_active is True
    assert test_user.is_admin is False


def test_pet_model(db_session, test_pet):
    """
    测试宠物模型
    """
    assert test_pet.id is not None
    assert test_pet.name == "测试宠物"
    assert test_pet.description == "这是一个测试宠物"
    assert test_pet.is_active is True


def test_task_model(db_session, test_task, test_pet):
    """
    测试任务模型
    """
    assert test_task.id is not None
    assert test_task.name == "测试任务"
    assert test_task.pet_id == test_pet.id
    assert test_task.affinity_reward == 1.0
    assert test_task.frequency_type == "daily"
    assert test_task.is_active is True


def test_achievement_model(db_session, test_achievement):
    """
    测试成就模型
    """
    assert test_achievement.id is not None
    assert test_achievement.name == "测试成就"
    assert test_achievement.condition_type == "total_completions"
    assert test_achievement.is_active is True


def test_user_pet_relationship(db_session, test_user, test_pet):
    """
    测试用户和宠物的关系
    """
    from app.crud.pet_affinity import pet_affinity as crud_affinity
    from schemas import PetAffinityCreate

    # 创建好感度记录
    affinity_data = PetAffinityCreate(
        user_id=test_user.id,
        pet_id=test_pet.id,
        affinity_value=10.0
    )

    affinity = crud_affinity.create(db_session, obj_in=affinity_data)

    # 测试关系
    assert affinity.user_id == test_user.id
    assert affinity.pet_id == test_pet.id
    assert affinity.affinity_value == 10.0

    # 测试反向关系
    assert affinity in test_user.pet_affinities
    assert affinity in test_pet.affinities


def test_user_task_completion_relationship(db_session, test_user, test_task):
    """
    测试用户和任务完成的关系
    """
    from app.crud.task_completion import task_completion as crud_completion
    from schemas import TaskCompletionCreate

    # 创建任务完成记录
    completion_data = TaskCompletionCreate(
        user_id=test_user.id,
        task_id=test_task.id
    )

    completion = crud_completion.create(db_session, obj_in=completion_data)

    # 测试关系
    assert completion.user_id == test_user.id
    assert completion.task_id == test_task.id

    # 测试反向关系
    assert completion in test_user.task_completions
    assert completion in test_task.completions


def test_user_achievement_relationship(db_session, test_user, test_achievement):
    """
    测试用户和成就的关系
    """
    from app.crud.user_achievement import user_achievement as crud_user_achievement
    from schemas import UserAchievementCreate

    # 创建用户成就记录
    user_achievement_data = UserAchievementCreate(
        user_id=test_user.id,
        achievement_id=test_achievement.id,
        is_unlocked=True
    )

    user_achievement = crud_user_achievement.create(db_session, obj_in=user_achievement_data)

    # 测试关系
    assert user_achievement.user_id == test_user.id
    assert user_achievement.achievement_id == test_achievement.id
    assert user_achievement.is_unlocked is True

    # 测试反向关系
    assert user_achievement in test_user.achievements
    assert user_achievement in test_achievement.user_achievements


def test_unique_constraints(db_session, test_user):
    """
    测试唯一约束
    """
    from app.crud.user import user as crud_user
    from schemas import UserCreate

    # 尝试创建具有相同openid的用户
    user_data = UserCreate(
        openid=test_user.openid,  # 重复的openid
        nickname="另一个用户"
    )

    with pytest.raises(IntegrityError):
        crud_user.create(db_session, obj_in=user_data)
        db_session.commit()

    # 回滚会话
    db_session.rollback()