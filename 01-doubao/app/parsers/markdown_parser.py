import re
from pathlib import Path
from .base_parser import BaseParser

class MarkdownParser(BaseParser):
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
            'file_type': 'markdown'
        }

    def get_title(self, content: str) -> str:
        lines = content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                return line[2:].strip()
            elif line.startswith('## '):
                return line[3:].strip()
            elif line and not line.startswith('---') and not line.startswith('=='):
                if len(line) > 0 and not line.startswith('[') and not line.startswith('!'):
                    return line
        return ''

    def get_summary(self, content: str, max_length: int = 200) -> str:
        text = re.sub(r'!\[.*?\]\(.*?\)', '', content)
        text = re.sub(r'\[.*?\]\(.*?\)', '', text)
        text = re.sub(r'^#.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^[-*+]\s', '', text, flags=re.MULTILINE)
        text = re.sub(r'`{1,3}.*?`{1,3}', '', text, flags=re.DOTALL)
        text = re.sub(r'^\s*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n+', '\n', text).strip()
        text = text.replace('\n', ' ')

        if len(text) > max_length:
            return text[:max_length] + '...'
        return text
