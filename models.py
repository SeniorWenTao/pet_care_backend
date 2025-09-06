from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Float, JSON, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.schema import UniqueConstraint
from datetime import datetime
import enum

from database import Base


class FrequencyType(str, enum.Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    CUSTOM = "custom"  # 自定义频率


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    openid = Column(String(255), unique=True, index=True, nullable=False)
    nickname = Column(String(50))
    avatar_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)

    # 关系
    pet_affinities = relationship("PetAffinity", back_populates="user", cascade="all, delete-orphan")
    task_completions = relationship("TaskCompletion", back_populates="user", cascade="all, delete-orphan")
    achievements = relationship("UserAchievement", back_populates="user", cascade="all, delete-orphan")


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True, nullable=False)
    description = Column(Text)
    image_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    affinities = relationship("PetAffinity", back_populates="pet", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="pet", cascade="all, delete-orphan")


class PetAffinity(Base):
    __tablename__ = "pet_affinities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    affinity_value = Column(Float, default=0.0)
    last_interaction = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="pet_affinities")
    pet = relationship("Pet", back_populates="affinities")

    # 唯一约束
    __table_args__ = (
        UniqueConstraint('user_id', 'pet_id', name='uix_user_pet'),
    )


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), index=True, nullable=False)
    description = Column(Text)
    affinity_reward = Column(Float, default=1.0, nullable=False)

    # 频率配置 - 支持更灵活的设置
    frequency_type = Column(Enum(FrequencyType), nullable=False, default=FrequencyType.DAILY)
    frequency_config = Column(JSON, default={
        "times_per_day": 1,  # 每天可完成次数
        "days_of_week": [],  # 周几可以完成 [0-6] 0=周日
        "days_of_month": [],  # 每月几号可以完成 [1-31]
        "months_of_year": [],  # 每年几月可以完成 [1-12]
        "custom_cron": None  # 自定义cron表达式
    })

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    pet = relationship("Pet", back_populates="tasks")
    completions = relationship("TaskCompletion", back_populates="task", cascade="all, delete-orphan")


class TaskCompletion(Base):
    __tablename__ = "task_completions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    completed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # 关系
    user = relationship("User", back_populates="task_completions")
    task = relationship("Task", back_populates="completions")

    # 索引
    __table_args__ = (
        UniqueConstraint('user_id', 'task_id', 'completed_at', name='uix_user_task_date'),
    )


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True, nullable=False)
    description = Column(Text)
    image_url = Column(String(500))
    condition_type = Column(String(50), nullable=False)  # streak, total, affinity, etc.
    condition_config = Column(JSON, nullable=False)  # 成就条件配置
    reward_type = Column(String(50))  # 奖励类型: badge, title, affinity_bonus
    reward_config = Column(JSON)  # 奖励配置
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user_achievements = relationship("UserAchievement", back_populates="achievement", cascade="all, delete-orphan")


class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    achievement_id = Column(Integer, ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False)
    progress = Column(JSON, default=dict)  # 存储成就进度
    is_unlocked = Column(Boolean, default=False)
    unlocked_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")

    # 唯一约束
    __table_args__ = (
        UniqueConstraint('user_id', 'achievement_id', name='uix_user_achievement'),
    )