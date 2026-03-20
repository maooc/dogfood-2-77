from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class DocumentStatus(Enum):
    NORMAL = "normal"
    FAVORITE = "favorite"
    ARCHIVED = "archived"


@dataclass
class Document:
    id: Optional[int] = None
    title: str = ""
    content: str = ""
    file_path: Optional[str] = None
    file_type: str = "txt"
    category_id: Optional[int] = None
    status: DocumentStatus = DocumentStatus.NORMAL
    summary: str = ""
    notes: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    imported_at: datetime = field(default_factory=datetime.now)
    tags: List['Tag'] = field(default_factory=list)
    
    @property
    def is_favorite(self) -> bool:
        return self.status == DocumentStatus.FAVORITE
    
    @property
    def is_archived(self) -> bool:
        return self.status == DocumentStatus.ARCHIVED
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'file_path': self.file_path,
            'file_type': self.file_type,
            'category_id': self.category_id,
            'status': self.status.value,
            'summary': self.summary,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'imported_at': self.imported_at.isoformat() if self.imported_at else None,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Document':
        return cls(
            id=data.get('id'),
            title=data.get('title', ''),
            content=data.get('content', ''),
            file_path=data.get('file_path'),
            file_type=data.get('file_type', 'txt'),
            category_id=data.get('category_id'),
            status=DocumentStatus(data.get('status', 'normal')),
            summary=data.get('summary', ''),
            notes=data.get('notes', ''),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now(),
            imported_at=datetime.fromisoformat(data['imported_at']) if data.get('imported_at') else datetime.now(),
        )
