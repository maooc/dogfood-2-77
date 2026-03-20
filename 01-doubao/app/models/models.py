from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from .base import Base, BaseModel

document_tag = Table(
    'document_tag',
    Base.metadata,
    Column('document_id', Integer, ForeignKey('documents.id'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id'), primary_key=True)
)

class Category(Base, BaseModel):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    parent_id = Column(Integer, ForeignKey('categories.id'))
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    parent = relationship('Category', remote_side=[id])
    children = relationship('Category')
    documents = relationship('Document', back_populates='category')

class Document(Base, BaseModel):
    __tablename__ = 'documents'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text)
    summary = Column(Text)
    file_path = Column(String(500))
    file_type = Column(String(20))
    category_id = Column(Integer, ForeignKey('categories.id'))
    is_favorite = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    last_read_at = Column(DateTime)
    read_count = Column(Integer, default=0)

    category = relationship('Category', back_populates='documents')
    tags = relationship('Tag', secondary=document_tag, back_populates='documents')
    notes = relationship('Note', back_populates='document', cascade='all, delete-orphan')

class Tag(Base, BaseModel):
    __tablename__ = 'tags'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True)
    color = Column(String(20), default='#1976d2')
    created_at = Column(DateTime, default=datetime.now)

    documents = relationship('Document', secondary=document_tag, back_populates='tags')

class Note(Base, BaseModel):
    __tablename__ = 'notes'

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    document_id = Column(Integer, ForeignKey('documents.id'))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    document = relationship('Document', back_populates='notes')

class ImportRecord(Base, BaseModel):
    __tablename__ = 'import_records'

    id = Column(Integer, primary_key=True, index=True)
    file_path = Column(String(500), nullable=False)
    file_hash = Column(String(100))
    document_id = Column(Integer, ForeignKey('documents.id'))
    imported_at = Column(DateTime, default=datetime.now)
    status = Column(String(20), default='success')
    error_message = Column(Text)
