import hashlib
from typing import List, Optional
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Document, Category
from app.dao import DocumentDAO, CategoryDAO, ImportRecordDAO
from app.parsers import ParserFactory
from app.search import SearchIndexer
from .base_service import BaseService

class DocumentService(BaseService):
    def __init__(self, db: Session = None):
        super().__init__(db)
        self.document_dao = DocumentDAO(self.db)
        self.category_dao = CategoryDAO(self.db)
        self.import_record_dao = ImportRecordDAO(self.db)
        self.indexer = SearchIndexer()

    def _calculate_file_hash(self, file_path: str) -> str:
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def import_document(self, file_path: str, category_id: Optional[int] = None) -> dict:
        if not ParserFactory.is_supported(file_path):
            return {'success': False, 'error': '不支持的文件类型'}

        file_hash = self._calculate_file_hash(file_path)
        existing_record = self.import_record_dao.get_by_file_hash(file_hash)
        if existing_record:
            return {'success': False, 'error': '该文件已导入过', 'document_id': existing_record.document_id}

        parse_result = ParserFactory.parse_file(file_path)
        if not parse_result['success']:
            self.import_record_dao.create_failed(file_path, parse_result['error'])
            return parse_result

        document = self.document_dao.create(
            title=parse_result['title'],
            content=parse_result['content'],
            summary=parse_result['summary'],
            file_path=file_path,
            file_type=parse_result['file_type'],
            category_id=category_id
        )

        self.import_record_dao.create_success(file_path, file_hash, document.id)

        tags = []
        self.indexer.add_document(
            doc_id=document.id,
            title=document.title,
            content=document.content,
            tags=tags,
            category_id=document.category_id,
            created_at=document.created_at,
            updated_at=document.updated_at
        )

        return {
            'success': True,
            'document': document.to_dict(),
            'message': '导入成功'
        }

    def import_batch(self, file_paths: List[str], category_id: Optional[int] = None) -> dict:
        results = {
            'success': [],
            'failed': [],
            'skipped': []
        }

        for file_path in file_paths:
            result = self.import_document(file_path, category_id)
            if result['success']:
                results['success'].append({'file': file_path, 'document': result['document']})
            elif '已导入过' in result.get('error', ''):
                results['skipped'].append({'file': file_path, 'reason': result['error']})
            else:
                results['failed'].append({'file': file_path, 'reason': result['error']})

        return {
            'success': True,
            'results': results,
            'message': f'批量导入完成: 成功{len(results["success"])}个, 跳过{len(results["skipped"])}个, 失败{len(results["failed"])}个'
        }

    def get_document(self, document_id: int) -> Optional[Document]:
        document = self.document_dao.get_by_id(document_id)
        if document:
            self.document_dao.increment_read_count(document_id)
            document.last_read_at = datetime.now()
            self.db.commit()
        return document

    def update_document(self, document_id: int, **kwargs) -> Optional[Document]:
        document = self.document_dao.update(document_id, **kwargs)
        if document:
            index_data = {}
            if 'title' in kwargs:
                index_data['title'] = kwargs['title']
            if 'content' in kwargs:
                index_data['content'] = kwargs['content']
            if 'category_id' in kwargs:
                index_data['category_id'] = str(kwargs['category_id'])
            if index_data:
                self.indexer.update_document(document_id, **index_data)
        return document

    def delete_document(self, document_id: int) -> bool:
        self.indexer.delete_document(document_id)
        return self.document_dao.delete(document_id)

    def get_documents_by_category(self, category_id: int, page: int = 1, page_size: int = 50) -> dict:
        skip = (page - 1) * page_size
        documents = self.document_dao.get_by_category(category_id, skip=skip, limit=page_size)
        total = self.document_dao.count()
        return {
            'documents': [doc.to_dict() for doc in documents],
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }

    def get_favorites(self, page: int = 1, page_size: int = 50) -> dict:
        skip = (page - 1) * page_size
        documents = self.document_dao.get_favorites(skip=skip, limit=page_size)
        return {
            'documents': [doc.to_dict() for doc in documents],
            'total': len(documents),
            'page': page,
            'page_size': page_size
        }

    def toggle_favorite(self, document_id: int) -> Optional[Document]:
        return self.document_dao.toggle_favorite(document_id)

    def search_documents(self, keyword: str, page: int = 1, page_size: int = 50) -> dict:
        skip = (page - 1) * page_size
        search_results = self.indexer.search(keyword, limit=page * page_size)
        paginated_results = search_results[skip:skip + page_size]

        document_ids = [r['id'] for r in paginated_results]
        documents = []
        for doc_id in document_ids:
            doc = self.document_dao.get_by_id(doc_id)
            if doc:
                doc_dict = doc.to_dict()
                doc_dict['highlight'] = next((r['content'] for r in paginated_results if r['id'] == doc_id), '')
                documents.append(doc_dict)

        return {
            'documents': documents,
            'total': len(search_results),
            'page': page,
            'page_size': page_size,
            'total_pages': (len(search_results) + page_size - 1) // page_size
        }

    def get_recent_documents(self, limit: int = 10) -> List[dict]:
        documents = self.document_dao.get_recent(limit)
        return [doc.to_dict() for doc in documents]

    def get_all_documents(self, page: int = 1, page_size: int = 100) -> dict:
        skip = (page - 1) * page_size
        documents = self.document_dao.get_all(skip=skip, limit=page_size)
        total = self.document_dao.count()
        return {
            'documents': [doc.to_dict() for doc in documents],
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }

    def update_document_category(self, document_id: int, category_id: Optional[int]) -> dict:
        document = self.document_dao.update(document_id, category_id=category_id)
        if document:
            self.indexer.update_document(document_id, category_id=str(category_id) if category_id else '')
            return {'success': True, 'message': '分类更新成功'}
        return {'success': False, 'error': '文档不存在'}

    def delete_document(self, document_id: int) -> dict:
        self.indexer.delete_document(document_id)
        success = self.document_dao.delete(document_id)
        if success:
            return {'success': True, 'message': '删除成功'}
        return {'success': False, 'error': '删除失败'}

    def rebuild_index(self) -> dict:
        try:
            documents = self.document_dao.get_all()
            index_docs = []
            for doc in documents:
                index_docs.append({
                    'id': doc.id,
                    'title': doc.title,
                    'content': doc.content or '',
                    'tags': [tag.name for tag in doc.tags],
                    'category_id': doc.category_id,
                    'created_at': doc.created_at,
                    'updated_at': doc.updated_at
                })
            self.indexer.rebuild_index(index_docs)
            return {'success': True, 'message': f'索引重建完成，共处理{len(index_docs)}篇文档'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
