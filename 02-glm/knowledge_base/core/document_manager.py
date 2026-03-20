from typing import Optional, List, Callable
from datetime import datetime

from models import Document, DocumentStatus, Category, Tag
from .database import Database
from .indexer import Indexer


class DocumentManager:
    def __init__(self):
        self.db = Database()
        self.indexer = Indexer()
        self._document_change_callbacks: List[Callable] = []
    
    def register_change_callback(self, callback: Callable):
        self._document_change_callbacks.append(callback)
    
    def _notify_change(self, event_type: str, document: Optional[Document] = None):
        for callback in self._document_change_callbacks:
            callback(event_type, document)
    
    def create_document(self, title: str, content: str = "", category_id: Optional[int] = None) -> Document:
        document = Document(
            title=title,
            content=content,
            category_id=category_id,
            file_type="txt",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            imported_at=datetime.now()
        )
        self.db.add_document(document)
        self.indexer.index_document(document)
        self._notify_change('created', document)
        return document
    
    def update_document(self, document: Document) -> bool:
        result = self.db.update_document(document)
        if result:
            self.indexer.update_document(document)
            self._notify_change('updated', document)
        return result
    
    def delete_document(self, document_id: int) -> bool:
        document = self.db.get_document(document_id)
        if document:
            self.indexer.remove_document(document_id)
            result = self.db.delete_document(document_id)
            if result:
                self._notify_change('deleted', document)
            return result
        return False
    
    def get_document(self, document_id: int) -> Optional[Document]:
        return self.db.get_document(document_id)
    
    def get_documents_by_category(self, category_id: Optional[int] = None) -> List[Document]:
        return self.db.get_all_documents(category_id=category_id)
    
    def get_favorite_documents(self) -> List[Document]:
        return self.db.get_all_documents(status=DocumentStatus.FAVORITE)
    
    def get_all_documents(self) -> List[Document]:
        return self.db.get_all_documents()
    
    def toggle_favorite(self, document_id: int) -> bool:
        document = self.db.get_document(document_id)
        if document:
            if document.status == DocumentStatus.FAVORITE:
                document.status = DocumentStatus.NORMAL
            else:
                document.status = DocumentStatus.FAVORITE
            return self.update_document(document)
        return False
    
    def set_document_category(self, document_id: int, category_id: Optional[int]) -> bool:
        document = self.db.get_document(document_id)
        if document:
            document.category_id = category_id
            return self.update_document(document)
        return False
    
    def add_tag_to_document(self, document_id: int, tag: Tag) -> bool:
        document = self.db.get_document(document_id)
        if document and tag.id:
            if tag not in document.tags:
                document.tags.append(tag)
                self.db.update_tag_usage_count(tag.id, 1)
                return self.update_document(document)
        return False
    
    def remove_tag_from_document(self, document_id: int, tag_id: int) -> bool:
        document = self.db.get_document(document_id)
        if document:
            document.tags = [t for t in document.tags if t.id != tag_id]
            self.db.update_tag_usage_count(tag_id, -1)
            return self.update_document(document)
        return False
    
    def update_document_notes(self, document_id: int, notes: str) -> bool:
        document = self.db.get_document(document_id)
        if document:
            document.notes = notes
            return self.update_document(document)
        return False
    
    def update_document_summary(self, document_id: int, summary: str) -> bool:
        document = self.db.get_document(document_id)
        if document:
            document.summary = summary
            return self.update_document(document)
        return False
    
    def get_document_count(self, category_id: Optional[int] = None) -> int:
        return self.db.get_document_count(category_id)
