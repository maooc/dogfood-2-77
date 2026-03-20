from typing import List, Optional
from sqlalchemy.orm import Session
from app.models import Category
from .base_dao import BaseDAO

class CategoryDAO(BaseDAO[Category]):
    def __init__(self, db: Session):
        super().__init__(Category, db)

    def get_root_categories(self) -> List[Category]:
        return self.db.query(Category).filter(Category.parent_id.is_(None)).order_by(Category.sort_order).all()

    def get_children(self, parent_id: int) -> List[Category]:
        return self.db.query(Category).filter(Category.parent_id == parent_id).order_by(Category.sort_order).all()

    def get_by_name(self, name: str, parent_id: Optional[int] = None) -> Optional[Category]:
        query = self.db.query(Category).filter(Category.name == name)
        if parent_id:
            query = query.filter(Category.parent_id == parent_id)
        return query.first()

    def create_with_parent(self, name: str, parent_id: Optional[int] = None) -> Category:
        max_sort = self.db.query(Category).filter(Category.parent_id == parent_id).with_entities(Category.sort_order).order_by(Category.sort_order.desc()).first()
        sort_order = (max_sort[0] + 1) if max_sort else 0
        return self.create(name=name, parent_id=parent_id, sort_order=sort_order)

    def move(self, category_id: int, new_parent_id: Optional[int] = None) -> Optional[Category]:
        category = self.get_by_id(category_id)
        if category:
            category.parent_id = new_parent_id
            self.db.commit()
            self.db.refresh(category)
        return category
