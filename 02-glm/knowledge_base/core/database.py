import sqlite3
from pathlib import Path
from typing import Optional, List
from contextlib import contextmanager
from datetime import datetime

from config import config
from models import Document, DocumentStatus, Category, Tag


class Database:
    _instance: Optional['Database'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.db_path = config.db_path
        self._init_database()
    
    def _init_database(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    parent_id INTEGER,
                    description TEXT,
                    sort_order INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (parent_id) REFERENCES categories (id) ON DELETE SET NULL
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    color TEXT DEFAULT '#3498db',
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    usage_count INTEGER DEFAULT 0
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT,
                    file_path TEXT,
                    file_type TEXT DEFAULT 'txt',
                    category_id INTEGER,
                    status TEXT DEFAULT 'normal',
                    summary TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE SET NULL
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS document_tags (
                    document_id INTEGER,
                    tag_id INTEGER,
                    PRIMARY KEY (document_id, tag_id),
                    FOREIGN KEY (document_id) REFERENCES documents (id) ON DELETE CASCADE,
                    FOREIGN KEY (tag_id) REFERENCES tags (id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_documents_category ON documents(category_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_documents_status ON documents(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_document_tags_document ON document_tags(document_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_document_tags_tag ON document_tags(tag_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_categories_parent ON categories(parent_id)')
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def add_document(self, document: Document) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO documents (title, content, file_path, file_type, category_id, status, summary, notes, created_at, updated_at, imported_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                document.title, document.content, document.file_path, document.file_type,
                document.category_id, document.status.value, document.summary, document.notes,
                document.created_at, document.updated_at, document.imported_at
            ))
            document.id = cursor.lastrowid
            
            for tag in document.tags:
                self._add_tag_to_document(cursor, document.id, tag.id)
            
            conn.commit()
            return document.id
    
    def update_document(self, document: Document) -> bool:
        if document.id is None:
            return False
        
        document.updated_at = datetime.now()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE documents SET title=?, content=?, category_id=?, status=?, summary=?, notes=?, updated_at=?
                WHERE id=?
            ''', (
                document.title, document.content, document.category_id,
                document.status.value, document.summary, document.notes,
                document.updated_at, document.id
            ))
            
            cursor.execute('DELETE FROM document_tags WHERE document_id=?', (document.id,))
            for tag in document.tags:
                self._add_tag_to_document(cursor, document.id, tag.id)
            
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_document(self, document_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM documents WHERE id=?', (document_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_document(self, document_id: int) -> Optional[Document]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM documents WHERE id=?', (document_id,))
            row = cursor.fetchone()
            if row:
                doc = self._row_to_document(row)
                doc.tags = self._get_document_tags(cursor, document_id)
                return doc
            return None
    
    def get_all_documents(self, category_id: Optional[int] = None, status: Optional[DocumentStatus] = None) -> List[Document]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            query = 'SELECT * FROM documents WHERE 1=1'
            params = []
            
            if category_id is not None:
                query += ' AND category_id=?'
                params.append(category_id)
            
            if status is not None:
                query += ' AND status=?'
                params.append(status.value)
            
            query += ' ORDER BY updated_at DESC'
            
            cursor.execute(query, params)
            documents = []
            for row in cursor.fetchall():
                doc = self._row_to_document(row)
                doc.tags = self._get_document_tags(cursor, doc.id)
                documents.append(doc)
            
            return documents
    
    def search_documents(self, keyword: str) -> List[int]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id FROM documents 
                WHERE title LIKE ? OR content LIKE ? OR summary LIKE ? OR notes LIKE ?
                ORDER BY updated_at DESC
            ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
            return [row['id'] for row in cursor.fetchall()]
    
    def _row_to_document(self, row: sqlite3.Row) -> Document:
        return Document(
            id=row['id'],
            title=row['title'],
            content=row['content'] or '',
            file_path=row['file_path'],
            file_type=row['file_type'] or 'txt',
            category_id=row['category_id'],
            status=DocumentStatus(row['status'] or 'normal'),
            summary=row['summary'] or '',
            notes=row['notes'] or '',
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.now(),
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else datetime.now(),
            imported_at=datetime.fromisoformat(row['imported_at']) if row['imported_at'] else datetime.now(),
        )
    
    def _get_document_tags(self, cursor, document_id: int) -> List[Tag]:
        cursor.execute('''
            SELECT t.* FROM tags t
            JOIN document_tags dt ON t.id = dt.tag_id
            WHERE dt.document_id = ?
        ''', (document_id,))
        return [Tag(
            id=row['id'],
            name=row['name'],
            color=row['color'],
            description=row['description'],
            usage_count=row['usage_count']
        ) for row in cursor.fetchall()]
    
    def _add_tag_to_document(self, cursor, document_id: int, tag_id: int):
        if tag_id:
            cursor.execute('''
                INSERT OR IGNORE INTO document_tags (document_id, tag_id) VALUES (?, ?)
            ''', (document_id, tag_id))
    
    def add_category(self, category: Category) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO categories (name, parent_id, description, sort_order, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (category.name, category.parent_id, category.description, category.sort_order, category.created_at))
            category.id = cursor.lastrowid
            conn.commit()
            return category.id
    
    def update_category(self, category: Category) -> bool:
        if category.id is None:
            return False
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE categories SET name=?, parent_id=?, description=?, sort_order=?
                WHERE id=?
            ''', (category.name, category.parent_id, category.description, category.sort_order, category.id))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_category(self, category_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE documents SET category_id=NULL WHERE category_id=?', (category_id,))
            cursor.execute('DELETE FROM categories WHERE id=?', (category_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_category(self, category_id: int) -> Optional[Category]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM categories WHERE id=?', (category_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_category(row)
            return None
    
    def get_all_categories(self) -> List[Category]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM categories ORDER BY sort_order, name')
            return [self._row_to_category(row) for row in cursor.fetchall()]
    
    def get_category_tree(self) -> List[Category]:
        categories = self.get_all_categories()
        category_map = {cat.id: cat for cat in categories}
        root_categories = []
        
        for cat in categories:
            if cat.parent_id and cat.parent_id in category_map:
                category_map[cat.parent_id].children.append(cat)
            else:
                root_categories.append(cat)
        
        return root_categories
    
    def _row_to_category(self, row: sqlite3.Row) -> Category:
        return Category(
            id=row['id'],
            name=row['name'],
            parent_id=row['parent_id'],
            description=row['description'],
            sort_order=row['sort_order'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.now(),
        )
    
    def add_tag(self, tag: Tag) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO tags (name, color, description, created_at, usage_count)
                VALUES (?, ?, ?, ?, ?)
            ''', (tag.name, tag.color, tag.description, tag.created_at, tag.usage_count))
            if cursor.lastrowid:
                tag.id = cursor.lastrowid
            else:
                cursor.execute('SELECT id FROM tags WHERE name=?', (tag.name,))
                tag.id = cursor.fetchone()['id']
            conn.commit()
            return tag.id
    
    def update_tag(self, tag: Tag) -> bool:
        if tag.id is None:
            return False
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tags SET name=?, color=?, description=?
                WHERE id=?
            ''', (tag.name, tag.color, tag.description, tag.id))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_tag(self, tag_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM document_tags WHERE tag_id=?', (tag_id,))
            cursor.execute('DELETE FROM tags WHERE id=?', (tag_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_tag(self, tag_id: int) -> Optional[Tag]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tags WHERE id=?', (tag_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_tag(row)
            return None
    
    def get_all_tags(self) -> List[Tag]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tags ORDER BY usage_count DESC, name')
            return [self._row_to_tag(row) for row in cursor.fetchall()]
    
    def _row_to_tag(self, row: sqlite3.Row) -> Tag:
        return Tag(
            id=row['id'],
            name=row['name'],
            color=row['color'],
            description=row['description'],
            usage_count=row['usage_count']
        )
    
    def update_tag_usage_count(self, tag_id: int, delta: int = 1):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE tags SET usage_count = usage_count + ? WHERE id=?', (delta, tag_id))
            conn.commit()
    
    def get_document_count(self, category_id: Optional[int] = None) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if category_id is not None:
                cursor.execute('SELECT COUNT(*) as count FROM documents WHERE category_id=?', (category_id,))
            else:
                cursor.execute('SELECT COUNT(*) as count FROM documents')
            return cursor.fetchone()['count']
