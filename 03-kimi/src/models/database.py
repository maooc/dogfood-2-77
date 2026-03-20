import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager


class Database:
    def __init__(self, db_path: str = "knowledge_base.db"):
        self.db_path = db_path
        self._init_database()

    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_database(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # 文档表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    content_type TEXT NOT NULL DEFAULT 'markdown',
                    file_path TEXT,
                    file_hash TEXT UNIQUE,
                    category_id INTEGER,
                    summary TEXT,
                    is_favorite INTEGER DEFAULT 0,
                    read_count INTEGER DEFAULT 0,
                    word_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
                )
            """)
            
            # 分类表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    parent_id INTEGER,
                    sort_order INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE CASCADE
                )
            """)
            
            # 标签表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    color TEXT DEFAULT '#6B7280',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 文档标签关联表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS document_tags (
                    document_id INTEGER,
                    tag_id INTEGER,
                    PRIMARY KEY (document_id, tag_id),
                    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
                    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
                )
            """)
            
            # 备注表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
                )
            """)
            
            # 全文搜索索引表 (用于记录索引状态)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS search_index_status (
                    document_id INTEGER PRIMARY KEY,
                    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
                )
            """)
            
            # 插入默认分类
            cursor.execute("""
                INSERT OR IGNORE INTO categories (id, name, sort_order) 
                VALUES (1, '未分类', 0)
            """)
            
            # 创建索引
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_docs_category ON documents(category_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_docs_favorite ON documents(is_favorite)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_docs_updated ON documents(updated_at DESC)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_notes_doc ON notes(document_id)")


class DocumentModel:
    def __init__(self, db: Database):
        self.db = db

    def create(self, title: str, content: str, content_type: str = "markdown",
               file_path: Optional[str] = None, file_hash: Optional[str] = None,
               category_id: Optional[int] = None, summary: Optional[str] = None) -> int:
        word_count = len(content)
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO documents (title, content, content_type, file_path, file_hash,
                                     category_id, summary, word_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, content, content_type, file_path, file_hash,
                  category_id or 1, summary, word_count))
            return cursor.lastrowid

    def get_by_id(self, doc_id: int) -> Optional[Dict[str, Any]]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT d.*, c.name as category_name
                FROM documents d
                LEFT JOIN categories c ON d.category_id = c.id
                WHERE d.id = ?
            """, (doc_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all(self, category_id: Optional[int] = None, 
                favorite_only: bool = False,
                limit: int = 1000) -> List[Dict[str, Any]]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT d.*, c.name as category_name,
                       GROUP_CONCAT(t.name) as tags
                FROM documents d
                LEFT JOIN categories c ON d.category_id = c.id
                LEFT JOIN document_tags dt ON d.id = dt.document_id
                LEFT JOIN tags t ON dt.tag_id = t.id
            """
            conditions = []
            params = []
            
            if category_id:
                conditions.append("d.category_id = ?")
                params.append(category_id)
            if favorite_only:
                conditions.append("d.is_favorite = 1")
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            query += " GROUP BY d.id ORDER BY d.updated_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def update(self, doc_id: int, **kwargs) -> bool:
        allowed_fields = ['title', 'content', 'category_id', 'summary', 'is_favorite']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        if 'content' in updates:
            updates['word_count'] = len(updates['content'])
        
        updates['updated_at'] = datetime.now().isoformat()
        
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
            values = list(updates.values()) + [doc_id]
            cursor.execute(f"UPDATE documents SET {set_clause} WHERE id = ?", values)
            return cursor.rowcount > 0

    def delete(self, doc_id: int) -> bool:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            return cursor.rowcount > 0

    def increment_read_count(self, doc_id: int):
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE documents SET read_count = read_count + 1 WHERE id = ?
            """, (doc_id,))

    def get_statistics(self) -> Dict[str, Any]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as total FROM documents")
            total = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as favorites FROM documents WHERE is_favorite = 1")
            favorites = cursor.fetchone()['favorites']
            
            cursor.execute("SELECT SUM(word_count) as total_words FROM documents")
            total_words = cursor.fetchone()['total_words'] or 0
            
            return {
                'total_documents': total,
                'favorite_documents': favorites,
                'total_words': total_words
            }


class CategoryModel:
    def __init__(self, db: Database):
        self.db = db

    def create(self, name: str, parent_id: Optional[int] = None) -> int:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO categories (name, parent_id)
                VALUES (?, ?)
            """, (name, parent_id))
            return cursor.lastrowid

    def get_all(self) -> List[Dict[str, Any]]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.*, COUNT(d.id) as document_count
                FROM categories c
                LEFT JOIN documents d ON c.id = d.category_id
                GROUP BY c.id
                ORDER BY c.sort_order, c.name
            """)
            return [dict(row) for row in cursor.fetchall()]

    def get_tree(self) -> List[Dict[str, Any]]:
        categories = self.get_all()
        category_map = {c['id']: {**c, 'children': []} for c in categories}
        root = []
        
        for cat in categories:
            if cat['parent_id'] and cat['parent_id'] in category_map:
                category_map[cat['parent_id']]['children'].append(category_map[cat['id']])
            else:
                root.append(category_map[cat['id']])
        
        return root

    def update(self, category_id: int, name: str) -> bool:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE categories SET name = ? WHERE id = ?", (name, category_id))
            return cursor.rowcount > 0

    def delete(self, category_id: int) -> bool:
        if category_id == 1:
            return False
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
            return cursor.rowcount > 0


class TagModel:
    def __init__(self, db: Database):
        self.db = db

    def create(self, name: str, color: str = "#6B7280") -> int:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO tags (name, color) VALUES (?, ?)
            """, (name, color))
            if cursor.lastrowid:
                return cursor.lastrowid
            cursor.execute("SELECT id FROM tags WHERE name = ?", (name,))
            return cursor.fetchone()['id']

    def get_all(self) -> List[Dict[str, Any]]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.*, COUNT(dt.document_id) as document_count
                FROM tags t
                LEFT JOIN document_tags dt ON t.id = dt.tag_id
                GROUP BY t.id
                ORDER BY document_count DESC, t.name
            """)
            return [dict(row) for row in cursor.fetchall()]

    def get_by_document(self, doc_id: int) -> List[Dict[str, Any]]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.* FROM tags t
                JOIN document_tags dt ON t.id = dt.tag_id
                WHERE dt.document_id = ?
            """, (doc_id,))
            return [dict(row) for row in cursor.fetchall()]

    def add_to_document(self, doc_id: int, tag_id: int):
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO document_tags (document_id, tag_id)
                VALUES (?, ?)
            """, (doc_id, tag_id))

    def remove_from_document(self, doc_id: int, tag_id: int):
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM document_tags WHERE document_id = ? AND tag_id = ?
            """, (doc_id, tag_id))

    def delete(self, tag_id: int) -> bool:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
            return cursor.rowcount > 0


class NoteModel:
    def __init__(self, db: Database):
        self.db = db

    def create(self, doc_id: int, content: str) -> int:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO notes (document_id, content) VALUES (?, ?)
            """, (doc_id, content))
            return cursor.lastrowid

    def get_by_document(self, doc_id: int) -> List[Dict[str, Any]]:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM notes WHERE document_id = ? ORDER BY created_at DESC
            """, (doc_id,))
            return [dict(row) for row in cursor.fetchall()]

    def update(self, note_id: int, content: str) -> bool:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE notes SET content = ?, updated_at = ? WHERE id = ?
            """, (content, datetime.now().isoformat(), note_id))
            return cursor.rowcount > 0

    def delete(self, note_id: int) -> bool:
        with self.db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return cursor.rowcount > 0
