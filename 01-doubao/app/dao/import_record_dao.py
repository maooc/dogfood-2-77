from typing import Optional
from sqlalchemy.orm import Session
from app.models import ImportRecord
from .base_dao import BaseDAO

class ImportRecordDAO(BaseDAO[ImportRecord]):
    def __init__(self, db: Session):
        super().__init__(ImportRecord, db)

    def get_by_file_path(self, file_path: str) -> Optional[ImportRecord]:
        return self.db.query(ImportRecord).filter(ImportRecord.file_path == file_path).first()

    def get_by_file_hash(self, file_hash: str) -> Optional[ImportRecord]:
        return self.db.query(ImportRecord).filter(ImportRecord.file_hash == file_hash).first()

    def create_success(self, file_path: str, file_hash: str, document_id: int) -> ImportRecord:
        return self.create(
            file_path=file_path,
            file_hash=file_hash,
            document_id=document_id,
            status='success'
        )

    def create_failed(self, file_path: str, error_message: str) -> ImportRecord:
        return self.create(
            file_path=file_path,
            status='failed',
            error_message=error_message
        )
