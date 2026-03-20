from sqlalchemy.orm import Session
from app.models import get_db

class BaseService:
    def __init__(self, db: Session = None):
        self._db = db
        self._db_provided = db is not None

    @property
    def db(self) -> Session:
        if not self._db:
            self._db = next(get_db())
        return self._db

    def close(self):
        if not self._db_provided and self._db:
            self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
