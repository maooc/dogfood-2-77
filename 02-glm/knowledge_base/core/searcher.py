from typing import List, Optional
from dataclasses import dataclass

from whoosh.qparser import MultifieldParser, QueryParser, OrGroup

from .indexer import Indexer
from .database import Database
from models import Document
from config import config


@dataclass
class SearchResult:
    document_id: int
    title: str
    score: float
    highlights: Optional[str] = None


class Searcher:
    def __init__(self):
        self.indexer = Indexer()
        self.db = Database()
    
    def search(self, query: str, limit: Optional[int] = None) -> List[SearchResult]:
        if not query.strip():
            return []
        
        if limit is None:
            limit = config.SEARCH_RESULTS_LIMIT
        
        index = self.indexer._get_index()
        
        fields = ['title', 'content', 'summary', 'notes', 'tags']
        parser = MultifieldParser(fields, schema=index.schema, group=OrGroup)
        
        try:
            parsed_query = parser.parse(query)
        except Exception:
            return []
        
        results = []
        with index.searcher() as searcher:
            hits = searcher.search(parsed_query, limit=limit)
            
            for hit in hits:
                doc_id = int(hit['doc_id'])
                
                highlights = None
                if 'content' in hit:
                    try:
                        highlights = hit.highlights('content')
                    except Exception:
                        pass
                
                results.append(SearchResult(
                    document_id=doc_id,
                    title=hit.get('title', ''),
                    score=hit.score,
                    highlights=highlights
                ))
        
        return results
    
    def search_by_tag(self, tag_name: str, limit: Optional[int] = None) -> List[SearchResult]:
        if limit is None:
            limit = config.SEARCH_RESULTS_LIMIT
        
        index = self.indexer._get_index()
        
        parser = QueryParser('tags', schema=index.schema)
        
        try:
            parsed_query = parser.parse(tag_name)
        except Exception:
            return []
        
        results = []
        with index.searcher() as searcher:
            hits = searcher.search(parsed_query, limit=limit)
            
            for hit in hits:
                doc_id = int(hit['doc_id'])
                results.append(SearchResult(
                    document_id=doc_id,
                    title=hit.get('title', ''),
                    score=hit.score
                ))
        
        return results
    
    def search_by_category(self, category_id: int, limit: Optional[int] = None) -> List[SearchResult]:
        if limit is None:
            limit = config.SEARCH_RESULTS_LIMIT
        
        index = self.indexer._get_index()
        
        parser = QueryParser('category_id', schema=index.schema)
        
        try:
            parsed_query = parser.parse(str(category_id))
        except Exception:
            return []
        
        results = []
        with index.searcher() as searcher:
            hits = searcher.search(parsed_query, limit=limit)
            
            for hit in hits:
                doc_id = int(hit['doc_id'])
                results.append(SearchResult(
                    document_id=doc_id,
                    title=hit.get('title', ''),
                    score=hit.score
                ))
        
        return results
    
    def get_all_document_ids(self) -> List[int]:
        index = self.indexer._get_index()
        
        with index.searcher() as searcher:
            hits = searcher.search(Every(), limit=None)
            return [int(hit['doc_id']) for hit in hits]
    
    def search_documents(self, query: str) -> List[Document]:
        results = self.search(query)
        documents = []
        for result in results:
            doc = self.db.get_document(result.document_id)
            if doc:
                documents.append(doc)
        return documents
