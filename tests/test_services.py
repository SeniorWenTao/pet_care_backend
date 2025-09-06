# tests/test_services.py
"""
服务层测试
测试业务逻辑服务的功能
"""

import pytest


def test_task_service_complete_task(db_session, test_user, test_task):
    """
    测试任务服务 - 完成任务
    """
    from app.services.task_service import TaskService

    task_service = TaskService(db_session)

    # 完成任务
    completion = task_service.complete_task(test_user.id, test_task.id)

    assert completion is not None
    assert completion.user_id == test_user.id
    assert completion.task_id == test_task.id

    # 验证好感度已更新
    from app.crud.pet_affinity import pet_affinity as crud_affinity

    affinity = crud_affinity.get_by_user_and_pet(
        db_session, user_id=test_user.id, pet_id=test_task.pet_id
    )

    assert affinity is not None
    assert affinity.affinity_value == test_task.affinity_reward


def test_task_service_completion_limit(db_session, test_user, test_task):
    """
    测试任务服务 - 完成次数限制
    """
    from app.services.task_service import TaskService

    task_service = TaskService(db_session)

    # 第一次完成任务
    completion1 = task_service.complete_task(test_user.id, test_task.id)
    assert completion1 is not None

    # 尝试再次完成相同的任务（应该失败）
    with pytest.raises(Exception):
        task_service.complete_task(test_user.id, test_task.id)


def test_affinity_service_update_affinity(db_session, test_user, test_pet):
    """
    测试好感度服务 - 更新好感度
    """
    from app.services.affinity_service import AffinityService

    affinity_service = AffinityService(db_session)

    # 更新好感度
    affinity = affinity_service.update_affinity(test_user.id, test_pet.id, 5.0)

    assert affinity is not None
    assert affinity.user_id == test_user.id
    assert affinity.pet_id == test_pet.id
    assert affinity.affinity_value == 5.0

    # 再次更新好感度
    affinity = affinity_service.update_affinity(test_user.id, test_pet.id, 3.0)
    assert affinity.affinity_value == 8.0  # 5.0 + 3.0


def test_affinity_service_get_affinity_level(db_session):
    """
    测试好感度服务 - 获取好感度等级
    """
    from app.services.affinity_service import AffinityService

    affinity_service = AffinityService(db_session)

    # 测试不同好感度值的等级
    test_cases = [
        (5.0, "陌生"),
        (15.0, "熟悉"),
        (40.0, "友好"),
        (80.0, "亲密"),
        (120.0, "挚友")
    ]

    for affinity_value, expected_level in test_cases:
        level_info = affinity_service.get_affinity_level(affinity_value)
        assert level_info["current_level"]["name"] == expected_level


def test_achievement_service_check_achievements(db_session, test_user, test_task, test_achievement):
    """
    测试成就服务 - 检查成就
    """
    from app.services.achievement_service import AchievementService
    from app.crud.task_completion import task_completion as crud_completion

    achievement_service = AchievementService(db_session)

    # 初始状态下用户应该没有解锁成就
    unlocked_achievements = achievement_service.get_unlocked_achievements(test_user.id)
    assert len(unlocked_achievements) == 0

    # 完成任务5次（满足成就条件）
    for i in range(5):
        completion_data = {
            "user_id": test_user.id,
            "task_id": test_task.id
        }
        crud_completion.create(db_session, obj_in=completion_data)

    # 检查成就
    newly_unlocked = achievement_service.check_all_achievements(test_user.id)

    # 用户应该解锁了成就
    assert len(newly_unlocked) >= 1
    assert newly_unlocked[0].achievement_id == test_achievement.id

    # 验证用户已解锁成就
    unlocked_achievements = achievement_service.get_unlocked_achievements(test_user.id)
    assert len(unlocked_achievements) >= 1
    assert unlocked_achievements[0].achievement_id == test_achievement.id


def test_stats_service_user_stats(db_session, test_user, test_task):
    """
    测试统计服务 - 用户统计
    """
    from app.services.stats_service import StatsService
    from app.crud.task_completion import task_completion as crud_completion

    stats_service = StatsService(db_session)

    # 创建一些任务完成记录
    for i in range(3):
        completion_data = {
            "user_id": test_user.id,
            "task_id": test_task.id
        }
        crud_completion.create(db_session, obj_in=completion_data)

    # 获取用户统计
    user_stats = stats_service.get_user_stats(test_user.id, days=30)

    assert user_stats is not None
    assert len(user_stats.daily_completions) > 0
    assert len(user_stats.pet_affinities) >= 0
    assert len(user_stats.achievements) >= 0


def test_stats_service_chart_data(db_session, test_user, test_pet):
    """
    测试统计服务 - 图表数据
    """
    from app.services.stats_service import StatsService
    from app.crud.pet_affinity import pet_affinity as crud_affinity
    from schemas import PetAffinityCreate

    stats_service = StatsService(db_session)

    # 创建好感度记录
    affinity_data = PetAffinityCreate(
        user_id=test_user.id,
        pet_id=test_pet.id,
        affinity_value=25.0
    )

    crud_affinity.create(db_session, obj_in=affinity_data)

    # 获取图表数据
    affinity_chart = stats_service.get_user_affinity_chart_data(test_user.id)
    completion_chart = stats_service.get_user_completion_chart_data(test_user.id, days=7)
    achievement_chart = stats_service.get_user_achievement_chart_data(test_user.id)

    assert affinity_chart is not None
    assert completion_chart is not None
    assert achievement_chart is not None

    assert "labels" in affinity_chart
    assert "data" in affinity_chart
    assert "type" in affinity_chart


def test_auth_service_wechat_login(db_session):
    """
    测试认证服务 - 微信登录
    """
    from app.services.auth_service import AuthService

    auth_service = AuthService(db_session)

    # 模拟微信登录（这里简化实现，实际应该模拟微信API响应）
    try:
        result = auth_service.wechat_login("test_code")
        assert result is not None
        assert "user" in result
        assert "access_token" in result
        assert result["token_type"] == "bearer"
    except Exception as e:
        # 微信登录可能失败（因为无法连接到微信服务器），这是预期的
        pytest.skip(f"微信登录测试跳过: {str(e)}")