# crud/base.py
"""
基础CRUD类
提供通用的数据库操作功能
"""

from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    基础CRUD类，提供通用的数据库操作
    """

    def __init__(self, model: Type[ModelType]):
        """
        使用模型初始化CRUD类

        Args:
            model: SQLAlchemy模型类
        """
        self.model = model

    def get(self, db: Session, id: Any) -> Optional[ModelType]:
        """
        根据ID获取单个记录

        Args:
            db: 数据库会话
            id: 记录ID

        Returns:
            找到的记录或None
        """
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi(
            self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[ModelType]:
        """
        获取多个记录（支持分页）

        Args:
            db: 数据库会话
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            记录列表
        """
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: CreateSchemaType) -> ModelType:
        """
        创建新记录

        Args:
            db: 数据库会话
            obj_in: 包含创建数据的Pydantic模型

        Returns:
            新创建的记录
        """
        obj_in_data = jsonable_encoder(obj_in)
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
            self,
            db: Session,
            *,
            db_obj: ModelType,
            obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """
        更新现有记录

        Args:
            db: 数据库会话
            db_obj: 要更新的数据库对象
            obj_in: 包含更新数据的Pydantic模型或字典

        Returns:
            更新后的记录
        """
        obj_data = jsonable_encoder(db_obj)
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)

        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int) -> ModelType:
        """
        删除记录

        Args:
            db: 数据库会话
            id: 要删除的记录ID

        Returns:
            被删除的记录
        """
        obj = db.query(self.model).get(id)
        db.delete(obj)
        db.commit()
        return obj

    def count(self, db: Session) -> int:
        """
        统计记录总数

        Args:
            db: 数据库会话

        Returns:
            记录总数
        """
        return db.query(self.model).count()

    def exists(self, db: Session, *, id: int) -> bool:
        """
        检查记录是否存在

        Args:
            db: 数据库会话
            id: 记录ID

        Returns:
            是否存在
        """
        return db.query(self.model).filter(self.model.id == id).first() is not None

    def get_by_field(self, db: Session, *, field: str, value: Any) -> Optional[ModelType]:
        """
        根据字段值获取记录

        Args:
            db: 数据库会话
            field: 字段名
            value: 字段值

        Returns:
            找到的记录或None
        """
        return db.query(self.model).filter(getattr(self.model, field) == value).first()

    def get_multi_by_field(
            self, db: Session, *, field: str, value: Any, skip: int = 0, limit: int = 100
    ) -> List[ModelType]:
        """
        根据字段值获取多个记录

        Args:
            db: 数据库会话
            field: 字段名
            value: 字段值
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            记录列表
        """
        return (
            db.query(self.model)
            .filter(getattr(self.model, field) == value)
            .offset(skip)
            .limit(limit)
            .all()
        )