from typing import List, Optional
from sqlalchemy.orm import Session
from app.dao import TagDAO, DocumentDAO
from app.search import SearchIndexer
from .base_service import BaseService

class TagService(BaseService):
    def __init__(self, db: Session = None):
        super().__init__(db)
        self.tag_dao = TagDAO(self.db)
        self.document_dao = DocumentDAO(self.db)
        self.indexer = SearchIndexer()

    def get_all_tags(self):
        tags = self.tag_dao.get_all()
        return [tag.to_dict() for tag in tags]

    def get_tag(self, tag_id: int):
        tag = self.tag_dao.get_by_id(tag_id)
        return tag.to_dict() if tag else None

    def get_tag_by_name(self, name: str):
        tag = self.tag_dao.get_by_name(name)
        return tag.to_dict() if tag else None

    def create_tag(self, name: str, color: str = '#1976d2'):
        existing_tag = self.tag_dao.get_by_name(name)
        if existing_tag:
            return {'success': False, 'error': '标签已存在', 'tag': existing_tag.to_dict()}

        tag = self.tag_dao.create(name=name, color=color)
        return {'success': True, 'tag': tag.to_dict()}

    def update_tag(self, tag_id: int, name: str = None, color: str = None):
        update_data = {}
        if name:
            update_data['name'] = name
        if color:
            update_data['color'] = color

        tag = self.tag_dao.update(tag_id, **update_data)
        if tag:
            return {'success': True, 'tag': tag.to_dict()}
        return {'success': False, 'error': '标签不存在'}

    def delete_tag(self, tag_id: int):
        return self.tag_dao.delete(tag_id)

    def add_tag_to_document(self, tag_id: int, document_id: int):
        success = self.tag_dao.add_to_document(tag_id, document_id)
        if success:
            self._update_document_index_tags(document_id)
        return success

    def remove_tag_from_document(self, tag_id: int, document_id: int):
        success = self.tag_dao.remove_from_document(tag_id, document_id)
        if success:
            self._update_document_index_tags(document_id)
        return success

    def get_document_tags(self, document_id: int):
        tags = self.tag_dao.get_document_tags(document_id)
        return [tag.to_dict() for tag in tags]

    def get_or_create_tag(self, name: str, color: str = '#1976d2'):
        tag = self.tag_dao.get_or_create(name, color)
        return tag.to_dict()

    def add_tags_to_document(self, document_id: int, tag_names: List[str]):
        document = self.document_dao.get_by_id(document_id)
        if not document:
            return {'success': False, 'error': '文档不存在'}

        current_tags = {tag.name for tag in document.tags}
        for tag_name in tag_names:
            if tag_name not in current_tags:
                tag = self.tag_dao.get_or_create(tag_name)
                document.tags.append(tag)

        self.db.commit()
        self._update_document_index_tags(document_id)
        return {'success': True, 'tags': [tag.to_dict() for tag in document.tags]}

    def set_document_tags(self, document_id: int, tag_names: List[str]):
        document = self.document_dao.get_by_id(document_id)
        if not document:
            return {'success': False, 'error': '文档不存在'}

        document.tags = []
        for tag_name in tag_names:
            tag = self.tag_dao.get_or_create(tag_name)
            document.tags.append(tag)

        self.db.commit()
        self._update_document_index_tags(document_id)
        return {'success': True, 'tags': [tag.to_dict() for tag in document.tags]}

    def search_tags(self, keyword: str):
        tags = self.tag_dao.search_by_name(keyword)
        return [tag.to_dict() for tag in tags]

    def get_popular_tags(self, limit: int = 20):
        tags = self.tag_dao.get_popular(limit)
        return [tag.to_dict() for tag in tags]

    def get_documents_by_tag(self, tag_id: int, page: int = 1, page_size: int = 50):
        skip = (page - 1) * page_size
        documents = self.tag_dao.get_documents_by_tag(tag_id, skip=skip, limit=page_size)
        return {
            'documents': [doc.to_dict() for doc in documents],
            'total': len(documents),
            'page': page,
            'page_size': page_size
        }

    def _update_document_index_tags(self, document_id: int):
        document = self.document_dao.get_by_id(document_id)
        if document:
            tag_names = [tag.name for tag in document.tags]
            self.indexer.update_document(document_id, tags=tag_names)
