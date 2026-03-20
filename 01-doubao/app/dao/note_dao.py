from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models import Note
from .base_dao import BaseDAO

class NoteDAO(BaseDAO[Note]):
    def __init__(self, db: Session):
        super().__init__(Note, db)

    def get_by_document(self, document_id: int, skip: int = 0, limit: int = 100) -> List[Note]:
        return self.db.query(Note).filter(Note.document_id == document_id).order_by(desc(Note.created_at)).offset(skip).limit(limit).all()

    def create_for_document(self, document_id: int, content: str) -> Note:
        return self.create(content=content, document_id=document_id)

    def count_by_document(self, document_id: int) -> int:
        from sqlalchemy import func
        return self.db.query(func.count(Note.id)).filter(Note.document_id == document_id).scalar()
