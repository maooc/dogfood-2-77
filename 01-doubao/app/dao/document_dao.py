from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from app.models import Document, Tag
from .base_dao import BaseDAO

class DocumentDAO(BaseDAO[Document]):
    def __init__(self, db: Session):
        super().__init__(Document, db)

    def get_by_category(self, category_id: int, skip: int = 0, limit: int = 100) -> List[Document]:
        return self.db.query(Document).filter(Document.category_id == category_id).order_by(desc(Document.updated_at)).offset(skip).limit(limit).all()

    def get_favorites(self, skip: int = 0, limit: int = 100) -> List[Document]:
        return self.db.query(Document).filter(Document.is_favorite == True).order_by(desc(Document.updated_at)).offset(skip).limit(limit).all()

    def search_by_title(self, keyword: str, skip: int = 0, limit: int = 100) -> List[Document]:
        return self.db.query(Document).filter(Document.title.ilike(f'%{keyword}%')).order_by(desc(Document.updated_at)).offset(skip).limit(limit).all()

    def get_by_file_path(self, file_path: str) -> Optional[Document]:
        return self.db.query(Document).filter(Document.file_path == file_path).first()

    def toggle_favorite(self, document_id: int) -> Optional[Document]:
        document = self.get_by_id(document_id)
        if document:
            document.is_favorite = not document.is_favorite
            self.db.commit()
            self.db.refresh(document)
        return document

    def increment_read_count(self, document_id: int) -> Optional[Document]:
        document = self.get_by_id(document_id)
        if document:
            document.read_count += 1
            self.db.commit()
            self.db.refresh(document)
        return document

    def get_by_tag(self, tag_id: int, skip: int = 0, limit: int = 100) -> List[Document]:
        return self.db.query(Document).join(Document.tags).filter(Tag.id == tag_id).order_by(desc(Document.updated_at)).offset(skip).limit(limit).all()

    def get_recent(self, limit: int = 10) -> List[Document]:
        return self.db.query(Document).order_by(desc(Document.last_read_at)).limit(limit).all()
