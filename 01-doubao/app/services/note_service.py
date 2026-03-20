from typing import List, Optional
from sqlalchemy.orm import Session
from app.dao import NoteDAO
from .base_service import BaseService

class NoteService(BaseService):
    def __init__(self, db: Session = None):
        super().__init__(db)
        self.note_dao = NoteDAO(self.db)

    def get_notes_by_document(self, document_id: int, page: int = 1, page_size: int = 50):
        skip = (page - 1) * page_size
        notes = self.note_dao.get_by_document(document_id, skip=skip, limit=page_size)
        total = self.note_dao.count_by_document(document_id)
        return {
            'notes': [note.to_dict() for note in notes],
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }

    def get_note(self, note_id: int):
        note = self.note_dao.get_by_id(note_id)
        return note.to_dict() if note else None

    def create_note(self, document_id: int, content: str):
        note = self.note_dao.create_for_document(document_id, content)
        return {'success': True, 'note': note.to_dict()}

    def update_note(self, note_id: int, content: str):
        note = self.note_dao.update(note_id, content=content)
        if note:
            return {'success': True, 'note': note.to_dict()}
        return {'success': False, 'error': '备注不存在'}

    def delete_note(self, note_id: int):
        return self.note_dao.delete(note_id)
