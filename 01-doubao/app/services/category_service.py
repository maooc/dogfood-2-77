from typing import List, Optional
from sqlalchemy.orm import Session
from app.dao import CategoryDAO
from .base_service import BaseService

class CategoryService(BaseService):
    def __init__(self, db: Session = None):
        super().__init__(db)
        self.category_dao = CategoryDAO(self.db)

    def get_all_categories(self, hierarchical: bool = True):
        if hierarchical:
            return self._get_hierarchical_categories()
        categories = self.category_dao.get_all()
        return [cat.to_dict() for cat in categories]

    def _get_hierarchical_categories(self, parent_id: Optional[int] = None):
        categories = []
        for cat in self.category_dao.get_children(parent_id):
            cat_dict = cat.to_dict()
            cat_dict['children'] = self._get_hierarchical_categories(cat.id)
            categories.append(cat_dict)
        return categories

    def get_category(self, category_id: int):
        category = self.category_dao.get_by_id(category_id)
        return category.to_dict() if category else None

    def create_category(self, name: str, parent_id: Optional[int] = None):
        existing = self.category_dao.get_by_name(name, parent_id)
        if existing:
            return {'success': False, 'error': '该分类下已存在同名分类', 'category': existing.to_dict()}

        category = self.category_dao.create_with_parent(name, parent_id)
        return {'success': True, 'category': category.to_dict()}

    def update_category(self, category_id: int, name: str = None, parent_id: Optional[int] = None):
        update_data = {}
        if name:
            update_data['name'] = name
        if parent_id is not None:
            update_data['parent_id'] = parent_id

        category = self.category_dao.update(category_id, **update_data)
        if category:
            return {'success': True, 'category': category.to_dict()}
        return {'success': False, 'error': '分类不存在'}

    def delete_category(self, category_id: int, move_to_category_id: Optional[int] = None):
        children = self.category_dao.get_children(category_id)
        for child in children:
            self.category_dao.move(child.id, move_to_category_id)

        from app.dao import DocumentDAO
        document_dao = DocumentDAO(self.db)
        documents = document_dao.get_by_category(category_id)
        for doc in documents:
            document_dao.update(doc.id, category_id=move_to_category_id)

        success = self.category_dao.delete(category_id)
        return {'success': success, 'message': '分类已删除' if success else '删除失败'}

    def move_category(self, category_id: int, new_parent_id: Optional[int] = None):
        category = self.category_dao.move(category_id, new_parent_id)
        if category:
            return {'success': True, 'category': category.to_dict()}
        return {'success': False, 'error': '分类不存在'}

    def get_root_categories(self):
        categories = self.category_dao.get_root_categories()
        return [cat.to_dict() for cat in categories]

    def get_category_path(self, category_id: int):
        path = []
        current_id = category_id
        while current_id:
            category = self.category_dao.get_by_id(current_id)
            if category:
                path.insert(0, category.to_dict())
                current_id = category.parent_id
            else:
                break
        return path
