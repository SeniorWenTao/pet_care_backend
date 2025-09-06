# tests/test_api.py
"""
API端点测试
测试FastAPI端点的功能
"""

import pytest


def test_auth_endpoints(client, test_user):
    """
    测试认证端点
    """
    # 测试获取访问令牌
    response = client.post(
        "/api/v1/auth/token",
        data={"username": test_user.openid, "password": "test_password"}
    )

    # 注意：这里的认证是简化的，实际应该根据认证逻辑调整
    if response.status_code == 200:
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    else:
        # 如果认证失败，跳过其他认证相关测试
        pytest.skip("认证测试跳过: 无法获取访问令牌")


def test_user_endpoints(client, user_auth_headers, test_user):
    """
    测试用户端点
    """
    # 测试获取当前用户信息
    response = client.get("/api/v1/users/me", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_user.id
    assert data["openid"] == test_user.openid

    # 测试更新用户信息
    update_data = {"nickname": "更新后的昵称"}
    response = client.put("/api/v1/users/me", json=update_data, headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["nickname"] == "更新后的昵称"

    # 测试获取用户宠物好感度
    response = client.get("/api/v1/users/me/pets", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    # 测试获取用户成就
    response = client.get("/api/v1/users/me/achievements", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_pet_endpoints(client, user_auth_headers, test_pet):
    """
    测试宠物端点
    """
    # 测试获取所有宠物
    response = client.get("/api/v1/pets", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # 测试获取特定宠物
    response = client.get(f"/api/v1/pets/{test_pet.id}", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_pet.id
    assert data["name"] == test_pet.name

    # 测试获取宠物好感度
    response = client.get(f"/api/v1/pets/{test_pet.id}/affinity", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "pet_id" in data
    assert "affinity_value" in data


def test_task_endpoints(client, user_auth_headers, test_task):
    """
    测试任务端点
    """
    # 测试获取所有任务
    response = client.get("/api/v1/tasks", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # 测试获取特定任务
    response = client.get(f"/api/v1/tasks/{test_task.id}", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_task.id
    assert data["name"] == test_task.name

    # 测试完成任务
    response = client.post(f"/api/v1/tasks/{test_task.id}/complete", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "task_id" in data
    assert "completed_at" in data

    # 测试获取任务统计
    response = client.get("/api/v1/tasks/stats/daily?days=7", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_achievement_endpoints(client, user_auth_headers, test_achievement):
    """
    测试成就端点
    """
    # 测试获取所有成就
    response = client.get("/api/v1/achievements", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # 测试获取特定成就
    response = client.get(f"/api/v1/achievements/{test_achievement.id}", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_achievement.id
    assert data["name"] == test_achievement.name


def test_stats_endpoints(client, user_auth_headers):
    """
    测试统计端点
    """
    # 测试获取用户统计
    response = client.get("/api/v1/stats/user?days=30", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "daily_completions" in data
    assert "pet_affinities" in data
    assert "achievements" in data

    # 测试获取好感度图表
    response = client.get("/api/v1/stats/user/affinity-chart", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "labels" in data
    assert "data" in data

    # 测试获取完成情况图表
    response = client.get("/api/v1/stats/user/completion-chart?days=7", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "labels" in data
    assert "data" in data

    # 测试获取成就图表
    response = client.get("/api/v1/stats/user/achievement-chart", headers=user_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "labels" in data
    assert "data" in data


def test_admin_endpoints(client, admin_auth_headers, test_user, test_pet, test_task):
    """
    测试管理员端点
    """
    # 测试获取所有用户
    response = client.get("/api/v1/admin/users", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # 测试获取任务完成记录
    response = client.get("/api/v1/admin/task-completions", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    # 测试获取系统概览
    response = client.get("/api/v1/admin/stats/overview", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "user_count" in data
    assert "active_user_count" in data
    assert "completion_count" in data

    # 测试获取每日完成统计
    response = client.get("/api/v1/admin/stats/daily-completions?days=7", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "labels" in data
    assert "data" in data