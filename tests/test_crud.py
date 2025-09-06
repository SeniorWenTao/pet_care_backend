# tests/test_crud.py
"""
CRUD操作测试
测试数据库CRUD操作的功能
"""


def test_user_crud(db_session, test_user):
    """
    测试用户CRUD操作
    """
    from app.crud.user import user as crud_user

    # 测试获取用户
    user = crud_user.get(db_session, id=test_user.id)
    assert user is not None
    assert user.id == test_user.id

    # 测试通过openid获取用户
    user_by_openid = crud_user.get_by_openid(db_session, openid=test_user.openid)
    assert user_by_openid is not None
    assert user_by_openid.id == test_user.id

    # 测试获取多个用户
    users = crud_user.get_multi(db_session, skip=0, limit=10)
    assert len(users) >= 1
    assert users[0].id == test_user.id

    # 测试更新用户
    update_data = {"nickname": "更新后的用户"}
    updated_user = crud_user.update(db_session, db_obj=test_user, obj_in=update_data)
    assert updated_user.nickname == "更新后的用户"

    # 测试删除用户
    deleted_user = crud_user.remove(db_session, id=test_user.id)
    assert deleted_user.id == test_user.id

    # 验证用户已删除
    user_after_delete = crud_user.get(db_session, id=test_user.id)
    assert user_after_delete is None


def test_pet_crud(db_session, test_pet):
    """
    测试宠物CRUD操作
    """
    from app.crud.pet import pet as crud_pet

    # 测试获取宠物
    pet = crud_pet.get(db_session, id=test_pet.id)
    assert pet is not None
    assert pet.id == test_pet.id

    # 测试通过名称获取宠物
    pet_by_name = crud_pet.get_by_name(db_session, name=test_pet.name)
    assert pet_by_name is not None
    assert pet_by_name.id == test_pet.id

    # 测试获取活跃宠物
    active_pets = crud_pet.get_active_pets(db_session)
    assert len(active_pets) >= 1
    assert active_pets[0].id == test_pet.id

    # 测试更新宠物
    update_data = {"name": "更新后的宠物"}
    updated_pet = crud_pet.update(db_session, db_obj=test_pet, obj_in=update_data)
    assert updated_pet.name == "更新后的宠物"

    # 测试删除宠物
    deleted_pet = crud_pet.remove(db_session, id=test_pet.id)
    assert deleted_pet.id == test_pet.id

    # 验证宠物已删除
    pet_after_delete = crud_pet.get(db_session, id=test_pet.id)
    assert pet_after_delete is None


def test_task_crud(db_session, test_task, test_pet):
    """
    测试任务CRUD操作
    """
    from app.crud.task import task as crud_task

    # 测试获取任务
    task = crud_task.get(db_session, id=test_task.id)
    assert task is not None
    assert task.id == test_task.id

    # 测试通过名称获取任务
    task_by_name = crud_task.get_by_name(db_session, name=test_task.name)
    assert task_by_name is not None
    assert task_by_name.id == test_task.id

    # 测试获取宠物任务
    pet_tasks = crud_task.get_by_pet(db_session, pet_id=test_pet.id)
    assert len(pet_tasks) >= 1
    assert pet_tasks[0].id == test_task.id

    # 测试更新任务
    update_data = {"name": "更新后的任务"}
    updated_task = crud_task.update(db_session, db_obj=test_task, obj_in=update_data)
    assert updated_task.name == "更新后的任务"

    # 测试删除任务
    deleted_task = crud_task.remove(db_session, id=test_task.id)
    assert deleted_task.id == test_task.id

    # 验证任务已删除
    task_after_delete = crud_task.get(db_session, id=test_task.id)
    assert task_after_delete is None


def test_task_completion_crud(db_session, test_user, test_task):
    """
    测试任务完成记录CRUD操作
    """
    from app.crud.task_completion import task_completion as crud_completion
    from schemas import TaskCompletionCreate

    # 创建任务完成记录
    completion_data = TaskCompletionCreate(
        user_id=test_user.id,
        task_id=test_task.id
    )

    completion = crud_completion.create(db_session, obj_in=completion_data)
    assert completion.id is not None
    assert completion.user_id == test_user.id
    assert completion.task_id == test_task.id

    # 测试获取用户完成记录
    user_completions = crud_completion.get_user_completions(db_session, user_id=test_user.id)
    assert len(user_completions) >= 1
    assert user_completions[0].id == completion.id

    # 测试获取任务完成记录
    task_completions = crud_completion.get_task_completions(db_session, task_id=test_task.id)
    assert len(task_completions) >= 1
    assert task_completions[0].id == completion.id

    # 测试获取完成次数
    completions_count = crud_completion.get_completions_count(
        db_session, user_id=test_user.id, task_id=test_task.id
    )
    assert completions_count >= 1

    # 测试获取最近完成记录
    recent_completion = crud_completion.get_recent_completion(
        db_session, user_id=test_user.id, task_id=test_task.id
    )
    assert recent_completion is not None
    assert recent_completion.id == completion.id

    # 测试删除完成记录
    deleted_completion = crud_completion.remove(db_session, id=completion.id)
    assert deleted_completion.id == completion.id

    # 验证完成记录已删除
    completion_after_delete = crud_completion.get(db_session, id=completion.id)
    assert completion_after_delete is None


def test_achievement_crud(db_session, test_achievement):
    """
    测试成就CRUD操作
    """
    from app.crud.achievement import achievement as crud_achievement

    # 测试获取成就
    achievement = crud_achievement.get(db_session, id=test_achievement.id)
    assert achievement is not None
    assert achievement.id == test_achievement.id

    # 测试通过名称获取成就
    achievement_by_name = crud_achievement.get_by_name(db_session, name=test_achievement.name)
    assert achievement_by_name is not None
    assert achievement_by_name.id == test_achievement.id

    # 测试获取活跃成就
    active_achievements = crud_achievement.get_active_achievements(db_session)
    assert len(active_achievements) >= 1
    assert active_achievements[0].id == test_achievement.id

    # 测试更新成就
    update_data = {"name": "更新后的成就"}
    updated_achievement = crud_achievement.update(db_session, db_obj=test_achievement, obj_in=update_data)
    assert updated_achievement.name == "更新后的成就"

    # 测试删除成就
    deleted_achievement = crud_achievement.remove(db_session, id=test_achievement.id)
    assert deleted_achievement.id == test_achievement.id

    # 验证成就已删除
    achievement_after_delete = crud_achievement.get(db_session, id=test_achievement.id)
    assert achievement_after_delete is None


def test_pet_affinity_crud(db_session, test_user, test_pet):
    """
    测试宠物好感度CRUD操作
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
    assert affinity.id is not None
    assert affinity.user_id == test_user.id
    assert affinity.pet_id == test_pet.id
    assert affinity.affinity_value == 10.0

    # 测试获取用户和宠物的好感度
    user_pet_affinity = crud_affinity.get_by_user_and_pet(
        db_session, user_id=test_user.id, pet_id=test_pet.id
    )
    assert user_pet_affinity is not None
    assert user_pet_affinity.id == affinity.id

    # 测试获取用户所有好感度
    user_affinities = crud_affinity.get_user_affinities(db_session, user_id=test_user.id)
    assert len(user_affinities) >= 1
    assert user_affinities[0].id == affinity.id

    # 测试获取宠物所有好感度
    pet_affinities = crud_affinity.get_pet_affinities(db_session, pet_id=test_pet.id)
    assert len(pet_affinities) >= 1
    assert pet_affinities[0].id == affinity.id

    # 测试更新好感度
    updated_affinity = crud_affinity.update_affinity(
        db_session, user_id=test_user.id, pet_id=test_pet.id, amount=5.0
    )
    assert updated_affinity.affinity_value == 15.0  # 10.0 + 5.0

    # 测试获取最高好感度
    top_affinities = crud_affinity.get_top_affinities(db_session, user_id=test_user.id, limit=5)
    assert len(top_affinities) >= 1
    assert top_affinities[0].id == affinity.id

    # 测试删除好感度记录
    deleted_affinity = crud_affinity.remove(db_session, id=affinity.id)
    assert deleted_affinity.id == affinity.id

    # 验证好感度记录已删除
    affinity_after_delete = crud_affinity.get(db_session, id=affinity.id)
    assert affinity_after_delete is None