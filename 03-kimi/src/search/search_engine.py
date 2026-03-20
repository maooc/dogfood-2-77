import os
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from whoosh import index
from whoosh.fields import Schema, TEXT, ID, DATETIME, NUMERIC
from whoosh.qparser import MultifieldParser, QueryParser
from whoosh.query import Term, And, Or
from whoosh.analysis import StandardAnalyzer, StemmingAnalyzer


class SearchSchema:
    @staticmethod
    def get_schema() -> Schema:
        return Schema(
            doc_id=ID(stored=True, unique=True),
            title=TEXT(stored=True, analyzer=StemmingAnalyzer()),
            content=TEXT(stored=True, analyzer=StemmingAnalyzer()),
            summary=TEXT(stored=True),
            tags=TEXT(stored=True),
            category=TEXT(stored=True),
            created_at=DATETIME(stored=True),
            updated_at=DATETIME(stored=True),
        )


class SearchEngine:
    def __init__(self, index_dir: str = "search_index"):
        self.index_dir = Path(index_dir)
        self._index = None
        self._writer = None
        self._ensure_index()

    def _ensure_index(self):
        if not self.index_dir.exists():
            self.index_dir.mkdir(parents=True)
            self._index = index.create_in(self.index_dir, SearchSchema.get_schema())
        else:
            try:
                self._index = index.open_dir(self.index_dir)
            except index.EmptyIndexError:
                self._index = index.create_in(self.index_dir, SearchSchema.get_schema())

    def rebuild_index(self, documents: List[Dict[str, Any]]):
        if self.index_dir.exists():
            shutil.rmtree(self.index_dir)
        self._ensure_index()
        
        writer = self._index.writer()
        for doc in documents:
            self._add_document_to_writer(writer, doc)
        writer.commit()

    def _add_document_to_writer(self, writer, doc: Dict[str, Any]):
        tags = doc.get('tags', '') or ''
        if isinstance(tags, list):
            tags = ' '.join(tags)
        
        created_at = doc.get('created_at')
        updated_at = doc.get('updated_at')
        
        if isinstance(created_at, str):
            try:
                created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            except:
                created_at = datetime.now()
        
        if isinstance(updated_at, str):
            try:
                updated_at = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
            except:
                updated_at = datetime.now()
        
        writer.add_document(
            doc_id=str(doc['id']),
            title=doc.get('title', ''),
            content=doc.get('content', ''),
            summary=doc.get('summary', ''),
            tags=tags,
            category=doc.get('category_name', ''),
            created_at=created_at or datetime.now(),
            updated_at=updated_at or datetime.now(),
        )

    def add_document(self, doc: Dict[str, Any]):
        writer = self._index.writer()
        self._add_document_to_writer(writer, doc)
        writer.commit()

    def update_document(self, doc: Dict[str, Any]):
        writer = self._index.writer()
        writer.delete_by_term('doc_id', str(doc['id']))
        self._add_document_to_writer(writer, doc)
        writer.commit()

    def remove_document(self, doc_id: int):
        writer = self._index.writer()
        writer.delete_by_term('doc_id', str(doc_id))
        writer.commit()

    def search(self, query_string: str, limit: int = 50, 
               highlight: bool = True) -> List[Dict[str, Any]]:
        if not query_string.strip():
            return []
        
        with self._index.searcher() as searcher:
            parser = MultifieldParser(['title', 'content', 'tags'], self._index.schema)
            query = parser.parse(query_string)
            
            results = searcher.search(query, limit=limit)
            
            documents = []
            for result in results:
                doc = {
                    'id': int(result['doc_id']),
                    'title': result['title'],
                    'summary': result['summary'],
                    'category': result['category'],
                    'score': result.score,
                }
                
                if highlight:
                    if result.highlights('title'):
                        doc['highlighted_title'] = result.highlights('title')
                    if result.highlights('content'):
                        doc['highlighted_content'] = result.highlights('content')
                
                documents.append(doc)
            
            return documents

    def search_by_tag(self, tag: str, limit: int = 100) -> List[Dict[str, Any]]:
        with self._index.searcher() as searcher:
            query = Term('tags', tag.lower())
            results = searcher.search(query, limit=limit)
            
            return [{
                'id': int(result['doc_id']),
                'title': result['title'],
                'summary': result['summary'],
                'category': result['category'],
            } for result in results]

    def search_by_category(self, category: str, limit: int = 100) -> List[Dict[str, Any]]:
        with self._index.searcher() as searcher:
            query = Term('category', category.lower())
            results = searcher.search(query, limit=limit)
            
            return [{
                'id': int(result['doc_id']),
                'title': result['title'],
                'summary': result['summary'],
                'tags': result['tags'],
            } for result in results]

    def get_suggestions(self, query_string: str, limit: int = 10) -> List[str]:
        with self._index.searcher() as searcher:
            parser = QueryParser('title', self._index.schema)
            query = parser.parse(query_string + '*')
            
            results = searcher.search(query, limit=limit)
            suggestions = []
            
            for result in results:
                title = result['title']
                if title not in suggestions:
                    suggestions.append(title)
            
            return suggestions

    def get_stats(self) -> Dict[str, Any]:
        with self._index.searcher() as searcher:
            return {
                'indexed_documents': searcher.doc_count(),
            }


class SearchManager:
    def __init__(self, db, index_dir: str = "search_index"):
        self.db = db
        self.engine = SearchEngine(index_dir)
        self.document_model = None
        self.tag_model = None

    def set_models(self, document_model, tag_model):
        self.document_model = document_model
        self.tag_model = tag_model

    def index_document(self, doc_id: int):
        if not self.document_model:
            return
        
        doc = self.document_model.get_by_id(doc_id)
        if doc:
            tags = self.tag_model.get_by_document(doc_id) if self.tag_model else []
            doc['tags'] = ' '.join([t['name'] for t in tags])
            self.engine.add_document(doc)

    def update_document_index(self, doc_id: int):
        if not self.document_model:
            return
        
        doc = self.document_model.get_by_id(doc_id)
        if doc:
            tags = self.tag_model.get_by_document(doc_id) if self.tag_model else []
            doc['tags'] = ' '.join([t['name'] for t in tags])
            self.engine.update_document(doc)

    def remove_document_index(self, doc_id: int):
        self.engine.remove_document(doc_id)

    def rebuild_all(self):
        if not self.document_model:
            return
        
        documents = self.document_model.get_all(limit=10000)
        for doc in documents:
            tags = self.tag_model.get_by_document(doc['id']) if self.tag_model else []
            doc['tags'] = ' '.join([t['name'] for t in tags])
        
        self.engine.rebuild_index(documents)

    def search(self, query: str, **kwargs) -> List[Dict[str, Any]]:
        return self.engine.search(query, **kwargs)

    def search_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        return self.engine.search_by_tag(tag)

    def get_suggestions(self, query: str) -> List[str]:
        return self.engine.get_suggestions(query)
