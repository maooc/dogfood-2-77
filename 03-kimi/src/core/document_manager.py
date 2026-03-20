import hashlib
import re
from pathlib import Path
from typing import Optional, List, Dict, Any, Callable
from dataclasses import dataclass
from enum import Enum
import chardet

try:
    import frontmatter
    FRONTMATTER_AVAILABLE = True
except ImportError:
    FRONTMATTER_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


class DocumentType(Enum):
    MARKDOWN = "markdown"
    TEXT = "text"
    PDF = "pdf"


@dataclass
class ImportResult:
    success: bool
    document_id: Optional[int] = None
    title: Optional[str] = None
    error_message: Optional[str] = None


class PDFProcessor:
    """PDF 文档处理器"""
    
    @staticmethod
    def is_available() -> bool:
        return PDF_AVAILABLE
    
    @staticmethod
    def extract_text(file_path: str) -> tuple:
        """提取 PDF 文本内容，返回 (标题, 内容, 页数)"""
        if not PDF_AVAILABLE:
            raise ImportError("PyMuPDF 未安装，无法处理 PDF 文件")
        
        doc = fitz.open(file_path)
        
        # 提取标题（从第一页或元数据）
        title = doc.metadata.get('title', '')
        if not title:
            # 尝试从第一页提取标题
            first_page = doc[0]
            text = first_page.get_text()
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            if lines:
                title = lines[0][:100]  # 取第一行作为标题
        
        if not title:
            title = Path(file_path).stem
        
        # 提取所有文本
        full_text = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text()
            if page_text.strip():
                full_text.append(f"--- 第 {page_num + 1} 页 ---\n{page_text}")
        
        doc.close()
        
        content = '\n\n'.join(full_text)
        return title, content, len(full_text)
    
    @staticmethod
    def generate_summary(content: str, max_length: int = 200) -> str:
        """从 PDF 内容生成摘要"""
        # 清理文本
        text = re.sub(r'\s+', ' ', content).strip()
        
        # 移除页码标记
        text = re.sub(r'--- 第 \d+ 页 ---', '', text)
        
        if len(text) <= max_length:
            return text
        
        # 在句子边界截断
        truncated = text[:max_length]
        last_period = truncated.rfind('。')
        last_space = truncated.rfind(' ')
        
        cut_point = max(last_period, last_space)
        if cut_point > max_length * 0.7:
            return truncated[:cut_point + 1] + '...'
        return truncated + '...'
    
    @staticmethod
    def get_page_count(file_path: str) -> int:
        """获取 PDF 页数"""
        if not PDF_AVAILABLE:
            return 0
        doc = fitz.open(file_path)
        count = len(doc)
        doc.close()
        return count


class DocumentImporter:
    SUPPORTED_EXTENSIONS = {'.md', '.markdown', '.txt', '.text', '.pdf'}
    
    def __init__(self, document_model, tag_model):
        self.document_model = document_model
        self.tag_model = tag_model
        self._progress_callback: Optional[Callable[[str, int, int], None]] = None

    def set_progress_callback(self, callback: Callable[[str, int, int], None]):
        self._progress_callback = callback

    def _detect_encoding(self, file_path: Path) -> str:
        with open(file_path, 'rb') as f:
            raw_data = f.read()
            result = chardet.detect(raw_data)
            return result.get('encoding', 'utf-8') or 'utf-8'

    def _calculate_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:32]

    def _extract_title(self, content: str, file_path: Path) -> str:
        lines = content.strip().split('\n')
        
        # 尝试从第一行提取标题 (Markdown 标题)
        for line in lines[:5]:
            line = line.strip()
            if line.startswith('# '):
                return line[2:].strip()
            if line.startswith('## '):
                return line[3:].strip()
        
        # 使用文件名作为标题
        return file_path.stem

    def _generate_summary(self, content: str, max_length: int = 200) -> str:
        # 移除 Markdown 语法
        text = re.sub(r'[#*`\[\]\(\)]', '', content)
        text = re.sub(r'\s+', ' ', text).strip()
        
        if len(text) <= max_length:
            return text
        
        # 在句子边界截断
        truncated = text[:max_length]
        last_period = truncated.rfind('。')
        last_space = truncated.rfind(' ')
        
        cut_point = max(last_period, last_space)
        if cut_point > max_length * 0.7:
            return truncated[:cut_point + 1] + '...'
        return truncated + '...'

    def _parse_frontmatter(self, content: str) -> tuple:
        if not FRONTMATTER_AVAILABLE:
            return {}, content
        
        try:
            post = frontmatter.loads(content)
            return post.metadata, post.content
        except Exception:
            return {}, content

    def _import_text_file(self, path: Path, category_id: Optional[int]) -> ImportResult:
        """导入文本文件 (Markdown/TXT)"""
        try:
            encoding = self._detect_encoding(path)
            with open(path, 'r', encoding=encoding, errors='replace') as f:
                content = f.read()
            
            if not content.strip():
                return ImportResult(False, error_message="文件内容为空")
            
            # 解析 frontmatter
            metadata, content = self._parse_frontmatter(content)
            
            # 提取标题
            title = metadata.get('title') or self._extract_title(content, path)
            
            # 生成摘要
            summary = metadata.get('summary') or metadata.get('description') or self._generate_summary(content)
            
            # 计算文件哈希用于去重
            file_hash = self._calculate_hash(content)
            
            # 确定文档类型
            if path.suffix.lower() in {'.md', '.markdown'}:
                content_type = DocumentType.MARKDOWN.value
            else:
                content_type = DocumentType.TEXT.value
            
            # 创建文档
            doc_id = self.document_model.create(
                title=title,
                content=content,
                content_type=content_type,
                file_path=str(path),
                file_hash=file_hash,
                category_id=category_id,
                summary=summary
            )
            
            # 处理标签
            tags = metadata.get('tags', [])
            if isinstance(tags, str):
                tags = [t.strip() for t in tags.split(',')]
            
            for tag_name in tags:
                if tag_name:
                    tag_id = self.tag_model.create(tag_name)
                    self.tag_model.add_to_document(doc_id, tag_id)
            
            return ImportResult(True, doc_id, title)
            
        except Exception as e:
            return ImportResult(False, error_message=f"导入失败: {str(e)}")

    def _import_pdf_file(self, path: Path, category_id: Optional[int]) -> ImportResult:
        """导入 PDF 文件"""
        if not PDFProcessor.is_available():
            return ImportResult(
                False, 
                error_message="PDF 支持未启用，请安装 PyMuPDF: pip install pymupdf"
            )
        
        try:
            title, content, page_count = PDFProcessor.extract_text(str(path))
            
            if not content.strip():
                return ImportResult(False, error_message="PDF 内容为空或无法提取文本")
            
            # 生成摘要
            summary = PDFProcessor.generate_summary(content)
            
            # 计算文件哈希
            file_hash = self._calculate_hash(content)
            
            # 创建文档
            doc_id = self.document_model.create(
                title=title,
                content=content,
                content_type=DocumentType.PDF.value,
                file_path=str(path),
                file_hash=file_hash,
                category_id=category_id,
                summary=summary
            )
            
            return ImportResult(True, doc_id, title)
            
        except Exception as e:
            return ImportResult(False, error_message=f"PDF 导入失败: {str(e)}")

    def import_file(self, file_path: str, category_id: Optional[int] = None) -> ImportResult:
        path = Path(file_path)
        
        if not path.exists():
            return ImportResult(False, error_message=f"文件不存在: {file_path}")
        
        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            return ImportResult(False, error_message=f"不支持的文件类型: {path.suffix}")
        
        # 根据文件类型选择导入方法
        if path.suffix.lower() == '.pdf':
            return self._import_pdf_file(path, category_id)
        else:
            return self._import_text_file(path, category_id)

    def import_directory(self, dir_path: str, category_id: Optional[int] = None,
                        recursive: bool = True) -> List[ImportResult]:
        path = Path(dir_path)
        if not path.is_dir():
            return [ImportResult(False, error_message=f"不是有效的目录: {dir_path}")]
        
        results = []
        files = []
        
        if recursive:
            for ext in self.SUPPORTED_EXTENSIONS:
                files.extend(path.rglob(f"*{ext}"))
        else:
            for ext in self.SUPPORTED_EXTENSIONS:
                files.extend(path.glob(f"*{ext}"))
        
        total = len(files)
        for i, file_path in enumerate(files, 1):
            if self._progress_callback:
                self._progress_callback(str(file_path), i, total)
            
            result = self.import_file(str(file_path), category_id)
            results.append(result)
        
        return results


class DocumentReader:
    def __init__(self, document_model):
        self.document_model = document_model

    def get_document(self, doc_id: int) -> Optional[Dict[str, Any]]:
        doc = self.document_model.get_by_id(doc_id)
        if doc:
            self.document_model.increment_read_count(doc_id)
        return doc

    def get_recent_documents(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self.document_model.get_all(limit=limit)

    def get_favorites(self) -> List[Dict[str, Any]]:
        return self.document_model.get_all(favorite_only=True)

    def get_by_category(self, category_id: int) -> List[Dict[str, Any]]:
        return self.document_model.get_all(category_id=category_id)


class DocumentExporter:
    @staticmethod
    def export_to_markdown(doc: Dict[str, Any], output_path: str) -> bool:
        try:
            path = Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            content = f"# {doc['title']}\n\n"
            if doc.get('summary'):
                content += f"> {doc['summary']}\n\n"
            content += doc['content']
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception:
            return False

    @staticmethod
    def export_to_text(doc: Dict[str, Any], output_path: str) -> bool:
        try:
            path = Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            content = f"{doc['title']}\n{'=' * len(doc['title'])}\n\n"
            content += doc['content']
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception:
            return False
