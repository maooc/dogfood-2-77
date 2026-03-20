from pathlib import Path
from PyPDF2 import PdfReader
from .base_parser import BaseParser

class PdfParser(BaseParser):
    def parse(self, file_path: str) -> dict:
        if not self.validate_file(file_path):
            return {'success': False, 'error': '文件不存在或无效'}

        try:
            content = self._extract_text(file_path)
            if not content:
                return {'success': False, 'error': '无法提取PDF内容'}

            title = self.get_title(content) or self.get_file_name(file_path)
            summary = self.get_summary(content)

            return {
                'success': True,
                'title': title,
                'content': content,
                'summary': summary,
                'file_type': 'pdf'
            }
        except Exception as e:
            return {'success': False, 'error': f'PDF解析失败: {str(e)}'}

    def _extract_text(self, file_path: str) -> str:
        text = []
        try:
            with open(file_path, 'rb') as f:
                reader = PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
            return '\n'.join(text)
        except Exception:
            return ''

    def get_title(self, content: str) -> str:
        lines = content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 5 and len(line) < 200:
                if not line.isdigit() and not line.startswith('http'):
                    return line
        return ''

    def get_summary(self, content: str, max_length: int = 200) -> str:
        lines = content.strip().split('\n')
        non_empty_lines = [line.strip() for line in lines if line.strip()]
        text = ' '.join(non_empty_lines)

        if len(text) > max_length:
            return text[:max_length] + '...'
        return text
