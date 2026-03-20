from typing import List, Optional
from sqlalchemy.orm import Session
from app.models import Tag, Document
from .base_dao import BaseDAO

class TagDAO(BaseDAO[Tag]):
    def __init__(self, db: Session):
        super().__init__(Tag, db)

    def get_by_name(self, name: str) -> Optional[Tag]:
        return self.db.query(Tag).filter(Tag.name == name).first()

    def get_or_create(self, name: str, color: str = '#1976d2') -> Tag:
        tag = self.get_by_name(name)
        if not tag:
            tag = self.create(name=name, color=color)
        return tag

    def add_to_document(self, tag_id: int, document_id: int) -> bool:
        tag = self.get_by_id(tag_id)
        document = self.db.query(Document).get(document_id)
        if tag and document:
            if tag not in document.tags:
                document.tags.append(tag)
                self.db.commit()
            return True
        return False

    def remove_from_document(self, tag_id: int, document_id: int) -> bool:
        tag = self.get_by_id(tag_id)
        document = self.db.query(Document).get(document_id)
        if tag and document and tag in document.tags:
            document.tags.remove(tag)
            self.db.commit()
            return True
        return False

    def get_document_tags(self, document_id: int) -> List[Tag]:
        document = self.db.query(Document).get(document_id)
        return document.tags if document else []

    def search_by_name(self, keyword: str) -> List[Tag]:
        return self.db.query(Tag).filter(Tag.name.ilike(f'%{keyword}%')).all()

    def get_popular(self, limit: int = 20) -> List[Tag]:
        from sqlalchemy import func
        return self.db.query(Tag).join(Tag.documents).group_by(Tag.id).order_by(func.count(Document.id).desc()).limit(limit).all()
