from pathlib import Path
from .base_parser import BaseParser

class TextParser(BaseParser):
    def parse(self, file_path: str) -> dict:
        if not self.validate_file(file_path):
            return {'success': False, 'error': '文件不存在或无效'}

        content = self.read_file(file_path)
        if content is None:
            return {'success': False, 'error': '文件编码不支持'}

        title = self.get_title(content) or self.get_file_name(file_path)
        summary = self.get_summary(content)

        return {
            'success': True,
            'title': title,
            'content': content,
            'summary': summary,
            'file_type': 'text'
        }

    def get_title(self, content: str) -> str:
        lines = content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 0:
                return line[:100]
        return ''

    def get_summary(self, content: str, max_length: int = 200) -> str:
        lines = content.strip().split('\n')
        non_empty_lines = [line.strip() for line in lines if line.strip()]
        text = ' '.join(non_empty_lines)

        if len(text) > max_length:
            return text[:max_length] + '...'
        return text
