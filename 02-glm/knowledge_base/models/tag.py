from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Tag:
    id: Optional[int] = None
    name: str = ""
    color: str = "#3498db"
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    usage_count: int = 0
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'color': self.color,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'usage_count': self.usage_count,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Tag':
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            color=data.get('color', '#3498db'),
            description=data.get('description', ''),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            usage_count=data.get('usage_count', 0),
        )
    
    def __hash__(self):
        return hash(self.id) if self.id else hash(self.name)
    
    def __eq__(self, other):
        if isinstance(other, Tag):
            return self.id == other.id if self.id and other.id else self.name == other.name
        return False
