from .base import Base, engine, get_db
from .models import (
    Category,
    Document,
    Tag,
    Note,
    ImportRecord,
    document_tag
)

def init_db():
    Base.metadata.create_all(bind=engine)
