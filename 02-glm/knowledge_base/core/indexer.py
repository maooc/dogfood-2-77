import os
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from whoosh.index import create_in, exists_in, open_dir
from whoosh.fields import Schema, TEXT, ID, KEYWORD, DATETIME
from whoosh.qparser import QueryParser, MultifieldParser
from whoosh.query import Every

from config import config
from models import Document


class Indexer:
    def __init__(self):
        self.index_path = config.index_path
        self.schema = Schema(
            doc_id=ID(stored=True, unique=True),
            title=TEXT(stored=True),
            content=TEXT(stored=False),
            summary=TEXT(stored=False),
            notes=TEXT(stored=False),
            tags=KEYWORD(stored=False, commas=True),
            file_type=KEYWORD(stored=False),
            category_id=ID(stored=False),
            updated_at=DATETIME(stored=False, sortable=True)
        )
        self._ensure_index()
    
    def _ensure_index(self):
        if not exists_in(str(self.index_path)):
            os.makedirs(str(self.index_path), exist_ok=True)
            create_in(str(self.index_path), self.schema)
    
    def _get_index(self):
        return open_dir(str(self.index_path))
    
    def index_document(self, document: Document):
        if document.id is None:
            return
        
        index = self._get_index()
        writer = index.writer()
        
        try:
            writer.update_document(
                doc_id=str(document.id),
                title=document.title,
                content=document.content,
                summary=document.summary,
                notes=document.notes,
                tags=','.join([tag.name for tag in document.tags]),
                file_type=document.file_type,
                category_id=str(document.category_id) if document.category_id else None,
                updated_at=document.updated_at
            )
            writer.commit()
        except Exception:
            writer.cancel()
            raise
    
    def update_document(self, document: Document):
        self.index_document(document)
    
    def remove_document(self, document_id: int):
        index = self._get_index()
        writer = index.writer()
        
        try:
            writer.delete_by_term('doc_id', str(document_id))
            writer.commit()
        except Exception:
            writer.cancel()
            raise
    
    def rebuild_index(self, documents: List[Document]):
        if exists_in(str(self.index_path)):
            for f in self.index_path.iterdir():
                f.unlink()
        
        create_in(str(self.index_path), self.schema)
        
        for document in documents:
            self.index_document(document)
    
    def optimize(self):
        index = self._get_index()
        index.optimize()
