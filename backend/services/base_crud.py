"""Generic base CRUD service for SQLAlchemy models."""

from typing import Generic, List, Optional, Type, TypeVar
from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")


class BaseCRUD(Generic[ModelType]):
    """Reusable CRUD operations for SQLAlchemy models."""

    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, db: Session, item_id: int) -> Optional[ModelType]:
        return db.query(self.model).filter(self.model.id == item_id).first()

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def delete(self, db: Session, item_id: int) -> bool:
        obj = self.get(db, item_id)
        if not obj:
            return False
        db.delete(obj)
        db.commit()
        return True
