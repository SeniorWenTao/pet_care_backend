from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class FrequencyEnum(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


# 基础模型
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True


# 用户相关
class UserBase(BaseSchema):
    openid: str
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    pass

class UserUpdate(UserBase):
    pass

class User(UserBase):
    id: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


# 宠物相关
class PetBase(BaseSchema):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None


class PetCreate(PetBase):
    pass

class PetUpdate(PetBase):
    pass


class Pet(PetBase):
    id: int
    is_active: bool
    created_at: datetime


# 宠物好感度
class PetAffinityBase(BaseSchema):
    user_id: int
    pet_id: int
    affinity_value: float = 0.0


class PetAffinityCreate(PetAffinityBase):
    pass

class PetAffinityUpdate(PetAffinityBase):
    pass

class PetAffinity(PetAffinityBase):
    id: int
    last_interaction: datetime
    created_at: datetime
    user: Optional[User] = None
    pet: Optional[Pet] = None


# 任务相关
class TaskBase(BaseSchema):
    pet_id: int
    name: str
    description: Optional[str] = None
    affinity_reward: float = 1.0
    frequency: FrequencyEnum


class TaskCreate(TaskBase):
    pass

class TaskUpdate(TaskBase):
    pass


class Task(TaskBase):
    id: int
    is_active: bool
    created_at: datetime
    pet: Optional[Pet] = None


# 任务完成记录
class TaskCompletionBase(BaseSchema):
    user_id: int
    task_id: int


class TaskCompletionCreate(TaskCompletionBase):
    pass

class TaskCompletionUpdate(TaskCompletionBase):
    pass


class TaskCompletion(TaskCompletionBase):
    id: int
    completed_at: datetime
    user: Optional[User] = None
    task: Optional[Task] = None


# 成就相关
class AchievementBase(BaseSchema):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    condition_type: str
    condition_config: Dict[str, Any]
    reward_type: Optional[str] = None
    reward_config: Optional[Dict[str, Any]] = None


class AchievementCreate(AchievementBase):
    pass

class AchievementUpdate(AchievementBase):
    pass


class Achievement(AchievementBase):
    id: int
    is_active: bool
    created_at: datetime


# 用户成就
class UserAchievementBase(BaseSchema):
    user_id: int
    achievement_id: int
    progress: Dict[str, Any] = {}
    is_unlocked: bool = False


class UserAchievementCreate(UserAchievementBase):
    pass

class UserAchievementUpdate(UserAchievementBase):
    pass


class UserAchievement(UserAchievementBase):
    id: int
    unlocked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    achievement: Optional[Achievement] = None


# 统计相关
class DailyCompletionStats(BaseSchema):
    date: str
    count: int


class PetAffinityStats(BaseSchema):
    pet_name: str
    affinity_value: float


class AchievementStats(BaseSchema):
    name: str
    unlocked_count: int


class UserStats(BaseSchema):
    daily_completions: List[DailyCompletionStats]
    pet_affinities: List[PetAffinityStats]
    achievements: List[AchievementStats]


# Token和认证
class Token(BaseSchema):
    access_token: str
    token_type: str


class TokenData(BaseSchema):
    user_id: Optional[int] = None