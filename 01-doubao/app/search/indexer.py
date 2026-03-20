import os
import jieba
from pathlib import Path
from whoosh.index import create_in, open_dir, exists_in
from whoosh.fields import Schema, TEXT, ID, DATETIME, KEYWORD
from whoosh.qparser import QueryParser
from whoosh.analysis import Analyzer, Filter, LowercaseFilter, Token
from whoosh.query import Or, And, Term
from whoosh.highlight import ContextFragmenter, HtmlFormatter
from config import INDEX_DIR

class JiebaTokenizer:
    def __call__(self, value, **kwargs):
        t = Token()
        pos = 0
        for token in jieba.cut(value):
            t.text = token
            t.pos = pos
            t.startchar = pos
            t.endchar = pos + len(token)
            pos += len(token)
            yield t

class JiebaAnalyzer(Analyzer):
    def __init__(self):
        self.tokenizer = JiebaTokenizer()
        self.filters = [LowercaseFilter()]

    def __call__(self, value, **kwargs):
        tokens = self.tokenizer(value, **kwargs)
        for f in self.filters:
            tokens = f(tokens)
        return tokens

class SearchIndexer:
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.schema = Schema(
            id=ID(stored=True, unique=True),
            title=TEXT(stored=True, analyzer=JiebaAnalyzer()),
            content=TEXT(stored=True, analyzer=JiebaAnalyzer()),
            tags=KEYWORD(stored=True, commas=True, scorable=True),
            category_id=ID(stored=True),
            created_at=DATETIME(stored=True),
            updated_at=DATETIME(stored=True)
        )
        self.index_dir = INDEX_DIR
        self.ix = None
        self._init_index()
        self._initialized = True

    def _init_index(self):
        os.makedirs(self.index_dir, exist_ok=True)
        if exists_in(self.index_dir):
            self.ix = open_dir(self.index_dir)
        else:
            self.ix = create_in(self.index_dir, self.schema)

    def add_document(self, doc_id: int, title: str, content: str, tags: list = None, category_id: int = None, created_at=None, updated_at=None):
        with self.ix.writer() as writer:
            writer.update_document(
                id=str(doc_id),
                title=title,
                content=content,
                tags=','.join(tags) if tags else '',
                category_id=str(category_id) if category_id else '',
                created_at=created_at,
                updated_at=updated_at
            )

    def update_document(self, doc_id: int, **kwargs):
        with self.ix.writer() as writer:
            update_fields = {'id': str(doc_id)}
            for key, value in kwargs.items():
                if key == 'tags' and value:
                    update_fields[key] = ','.join(value)
                elif key in ['created_at', 'updated_at']:
                    update_fields[key] = value
                elif value is not None:
                    update_fields[key] = value
            writer.update_document(**update_fields)

    def delete_document(self, doc_id: int):
        with self.ix.writer() as writer:
            writer.delete_by_term('id', str(doc_id))

    def search(self, keyword: str, limit: int = 50, field: str = None):
        if not keyword.strip():
            return []

        results_list = []
        with self.ix.searcher() as searcher:
            if field:
                parser = QueryParser(field, self.schema)
                query = parser.parse(keyword)
            else:
                title_parser = QueryParser('title', self.schema)
                content_parser = QueryParser('content', self.schema)
                tags_parser = QueryParser('tags', self.schema)
                query = Or([
                    title_parser.parse(keyword),
                    content_parser.parse(keyword),
                    tags_parser.parse(keyword)
                ])

            results = searcher.search(query, limit=limit)
            results.fragmenter = ContextFragmenter(maxchars=200, surround=50)
            results.formatter = HtmlFormatter(tagname='em', classname='match')

            for hit in results:
                result = {
                    'id': int(hit.get('id', 0)),
                    'title': hit.get('title', ''),
                    'score': hit.score,
                    'content': hit.highlights('content') or hit.get('content', '')[:200] + '...' if len(hit.get('content', '')) > 200 else hit.get('content', ''),
                    'tags': hit.get('tags', '').split(',') if hit.get('tags') else []
                }
                results_list.append(result)

        return results_list

    def search_by_tag(self, tag: str, limit: int = 50):
        results_list = []
        with self.ix.searcher() as searcher:
            query = Term('tags', tag)
            results = searcher.search(query, limit=limit)
            for hit in results:
                result = {
                    'id': int(hit['id']),
                    'title': hit['title'],
                    'tags': hit.get('tags', '').split(',') if hit.get('tags') else []
                }
                results_list.append(result)
        return results_list

    def clear_index(self):
        if exists_in(self.index_dir):
            import shutil
            shutil.rmtree(self.index_dir)
        os.makedirs(self.index_dir, exist_ok=True)
        self.ix = create_in(self.index_dir, self.schema)

    def rebuild_index(self, documents: list):
        self.clear_index()
        with self.ix.writer() as writer:
            for doc in documents:
                writer.add_document(
                    id=str(doc['id']),
                    title=doc['title'],
                    content=doc.get('content', ''),
                    tags=','.join(doc.get('tags', [])),
                    category_id=str(doc.get('category_id', '')) if doc.get('category_id') else '',
                    created_at=doc.get('created_at'),
                    updated_at=doc.get('updated_at')
                )
