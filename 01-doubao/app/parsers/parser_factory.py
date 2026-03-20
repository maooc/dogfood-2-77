from pathlib import Path
from config import SUPPORTED_EXTENSIONS
from .base_parser import BaseParser
from .markdown_parser import MarkdownParser
from .text_parser import TextParser
from .pdf_parser import PdfParser

class ParserFactory:
    _parsers = {
        'markdown': MarkdownParser,
        'text': TextParser,
        'pdf': PdfParser
    }

    @classmethod
    def get_parser(cls, file_path: str) -> BaseParser:
        ext = Path(file_path).suffix.lower()
        parser_type = SUPPORTED_EXTENSIONS.get(ext)

        if not parser_type:
            raise ValueError(f"不支持的文件类型: {ext}")

        parser_class = cls._parsers.get(parser_type)
        if not parser_class:
            raise ValueError(f"未找到解析器: {parser_type}")

        return parser_class()

    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        ext = Path(file_path).suffix.lower()
        return ext in SUPPORTED_EXTENSIONS

    @classmethod
    def parse_file(cls, file_path: str) -> dict:
        parser = cls.get_parser(file_path)
        return parser.parse(file_path)
