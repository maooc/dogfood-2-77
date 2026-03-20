import os
from pathlib import Path
from typing import Optional, List, Tuple
from datetime import datetime

from models import Document, DocumentStatus
from config import config
from .database import Database
from .indexer import Indexer


class ImportResult:
    def __init__(self, success: bool, document: Optional[Document] = None, error: Optional[str] = None):
        self.success = success
        self.document = document
        self.error = error


class DocumentImporter:
    def __init__(self):
        self.db = Database()
        self.indexer = Indexer()
    
    def import_file(self, file_path: str, category_id: Optional[int] = None) -> ImportResult:
        path = Path(file_path)
        
        if not path.exists():
            return ImportResult(False, error=f"文件不存在: {file_path}")
        
        ext = path.suffix.lower()
        if ext not in config.SUPPORTED_EXTENSIONS:
            return ImportResult(False, error=f"不支持的文件类型: {ext}")
        
        try:
            if ext == '.pdf':
                title, content = self._read_pdf(path)
            else:
                title, content = self._read_file(path, ext)
            
            document = Document(
                title=title,
                content=content,
                file_path=str(path.absolute()),
                file_type=ext[1:],
                category_id=category_id,
                status=DocumentStatus.NORMAL,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                imported_at=datetime.now()
            )
            
            self.db.add_document(document)
            self.indexer.index_document(document)
            
            return ImportResult(True, document=document)
            
        except Exception as e:
            return ImportResult(False, error=f"导入失败: {str(e)}")
    
    def import_files(self, file_paths: List[str], category_id: Optional[int] = None) -> List[ImportResult]:
        results = []
        for file_path in file_paths:
            result = self.import_file(file_path, category_id)
            results.append(result)
        return results
    
    def import_directory(self, dir_path: str, category_id: Optional[int] = None, recursive: bool = True) -> List[ImportResult]:
        directory = Path(dir_path)
        
        if not directory.exists() or not directory.is_dir():
            return [ImportResult(False, error=f"目录不存在: {dir_path}")]
        
        file_paths = []
        if recursive:
            for ext in config.SUPPORTED_EXTENSIONS:
                file_paths.extend(directory.rglob(f'*{ext}'))
        else:
            for ext in config.SUPPORTED_EXTENSIONS:
                file_paths.extend(directory.glob(f'*{ext}'))
        
        return self.import_files([str(p) for p in file_paths], category_id)
    
    def _read_file(self, path: Path, ext: str) -> Tuple[str, str]:
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
        
        for encoding in encodings:
            try:
                with open(path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue
        else:
            raise ValueError(f"无法解码文件: {path}")
        
        title = self._extract_title(content, path.stem, ext)
        
        return title, content
    
    def _read_pdf(self, path: Path) -> Tuple[str, str]:
        try:
            import PyPDF2
        except ImportError:
            raise ImportError("PDF 支持需要安装 PyPDF2 库，请运行: pip install PyPDF2")
        
        with open(path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            
            title = None
            if reader.metadata:
                if reader.metadata.get('/Title'):
                    title = reader.metadata.get('/Title')
            
            if not title:
                title = path.stem
            
            text_parts = []
            total_pages = len(reader.pages)
            
            for i, page in enumerate(reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(f"--- 第 {i + 1} 页 ---\n{page_text}")
                except Exception:
                    text_parts.append(f"--- 第 {i + 1} 页 (无法提取文本) ---")
            
            content = f"[PDF 文档 - 共 {total_pages} 页]\n\n" + "\n\n".join(text_parts)
            
            return title, content
    
    def _extract_title(self, content: str, filename: str, ext: str) -> str:
        if ext == '.md':
            lines = content.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('# '):
                    return line[2:].strip()
        
        return filename
    
    def reimport_document(self, document_id: int) -> ImportResult:
        document = self.db.get_document(document_id)
        if not document:
            return ImportResult(False, error="文档不存在")
        
        if not document.file_path:
            return ImportResult(False, error="文档没有关联的源文件")
        
        path = Path(document.file_path)
        if not path.exists():
            return ImportResult(False, error=f"源文件不存在: {document.file_path}")
        
        try:
            ext = path.suffix.lower()
            
            if ext == '.pdf':
                title, content = self._read_pdf(path)
            else:
                title, content = self._read_file(path, ext)
            
            document.title = title
            document.content = content
            document.updated_at = datetime.now()
            
            self.db.update_document(document)
            self.indexer.update_document(document)
            
            return ImportResult(True, document=document)
            
        except Exception as e:
            return ImportResult(False, error=f"重新导入失败: {str(e)}")
