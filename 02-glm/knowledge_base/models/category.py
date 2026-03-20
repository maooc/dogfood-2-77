from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class Category:
    id: Optional[int] = None
    name: str = ""
    parent_id: Optional[int] = None
    description: str = ""
    sort_order: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    children: List['Category'] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'description': self.description,
            'sort_order': self.sort_order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Category':
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            parent_id=data.get('parent_id'),
            description=data.get('description', ''),
            sort_order=data.get('sort_order', 0),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
        )
    
    def add_child(self, child: 'Category'):
        child.parent_id = self.id
        self.children.append(child)
    
    def is_root(self) -> bool:
        return self.parent_id is None
