from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, 
    QScrollArea, QFrame, QStackedWidget, QPushButton
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QTextCursor, QColor

from models import Document
from ui.styles import Colors
from ui.widgets import EmptyState


class Reader(QWidget):
    document_changed = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_document: Optional[Document] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setObjectName("Reader")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.stack = QStackedWidget()
        layout.addWidget(self.stack)
        
        self.empty_state = EmptyState(
            title="开始使用知识库",
            description="从左侧选择文档开始阅读，\n或导入新文档到知识库。",
            icon="📖",
            action_text="导入文档"
        )
        self.empty_state.action_clicked.connect(self.document_changed.emit)
        self.stack.addWidget(self.empty_state)
        
        self.content_widget = QWidget()
        self.content_widget.setObjectName("Reader")
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(20, 16, 20, 12)
        header_layout.setSpacing(4)
        
        title_row = QHBoxLayout()
        self.type_icon = QLabel()
        self.type_icon.setStyleSheet("font-size: 16px;")
        title_row.addWidget(self.type_icon)
        
        self.title_label = QLabel()
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setWordWrap(True)
        title_row.addWidget(self.title_label, 1)
        
        header_layout.addLayout(title_row)
        
        self.meta_label = QLabel()
        self.meta_label.setObjectName("MetaLabel")
        header_layout.addWidget(self.meta_label)
        
        content_layout.addWidget(header)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"background-color: {Colors.BORDER}; max-height: 1px; margin: 0 20px;")
        content_layout.addWidget(line)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        self.content_text = QTextEdit()
        self.content_text.setObjectName("ContentArea")
        self.content_text.setReadOnly(True)
        self.content_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.content_text.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        content_font = QFont()
        content_font.setPointSize(10)
        self.content_text.setFont(content_font)
        
        scroll_area.setWidget(self.content_text)
        content_layout.addWidget(scroll_area, 1)
        
        self.stack.addWidget(self.content_widget)
        self.stack.setCurrentWidget(self.empty_state)
    
    def set_document(self, document: Optional[Document]):
        self._current_document = document
        
        if document is None:
            self.stack.setCurrentWidget(self.empty_state)
            return
        
        self.title_label.setText(document.title)
        
        type_icons = {
            'md': '📝',
            'txt': '📄',
            'pdf': '📕'
        }
        self.type_icon.setText(type_icons.get(document.file_type, '📄'))
        
        meta_parts = []
        meta_parts.append(f"类型: {document.file_type.upper()}")
        if document.created_at:
            meta_parts.append(f"创建: {document.created_at.strftime('%Y-%m-%d')}")
        if document.updated_at:
            meta_parts.append(f"更新: {document.updated_at.strftime('%Y-%m-%d %H:%M')}")
        
        self.meta_label.setText("  •  ".join(meta_parts))
        
        self._render_content(document)
        
        self.stack.setCurrentWidget(self.content_widget)
    
    def _render_content(self, document: Document):
        content = document.content
        
        if document.file_type == 'md':
            self._render_markdown(content)
        elif document.file_type == 'pdf':
            self._render_pdf(content)
        else:
            self.content_text.setPlainText(content)
        
        self.content_text.moveCursor(QTextCursor.Start)
    
    def _render_markdown(self, content: str):
        html = self._markdown_to_html(content)
        self.content_text.setHtml(html)
    
    def _render_pdf(self, content: str):
        html = self._pdf_to_html(content)
        self.content_text.setHtml(html)
    
    def _pdf_to_html(self, content: str) -> str:
        lines = content.split('\n')
        html_lines = []
        
        for line in lines:
            if line.startswith('--- 第') and '页' in line:
                html_lines.append(f'<div style="background-color: {Colors.BACKGROUND_DARK}; padding: 8px 12px; margin: 16px 0 8px 0; border-radius: 4px; font-weight: bold; color: {Colors.TEXT_SECONDARY};">{line.replace("--- ", "").replace(" ---", "")}</div>')
            elif line.startswith('[PDF 文档'):
                html_lines.append(f'<div style="background-color: {Colors.ACCENT}; color: white; padding: 8px 12px; border-radius: 4px; margin-bottom: 16px;">{line}</div>')
            elif line.strip():
                escaped = self._escape_html(line)
                html_lines.append(f'<p style="margin: 4px 0; line-height: 1.6;">{escaped}</p>')
            else:
                html_lines.append('<br>')
        
        return ''.join(html_lines)
    
    def _markdown_to_html(self, text: str) -> str:
        lines = text.split('\n')
        html_lines = []
        in_code_block = False
        in_list = False
        
        for line in lines:
            if line.strip().startswith('```'):
                if in_code_block:
                    html_lines.append('</code></pre>')
                    in_code_block = False
                else:
                    html_lines.append('<pre style="background-color: #f5f5f5; padding: 12px; border-radius: 4px; overflow-x: auto;"><code>')
                    in_code_block = True
                continue
            
            if in_code_block:
                html_lines.append(self._escape_html(line))
                continue
            
            stripped = line.strip()
            
            if stripped.startswith('# '):
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<h1 style="font-size: 20px; font-weight: bold; margin: 16px 0 8px 0;">{self._escape_html(stripped[2:])}</h1>')
            elif stripped.startswith('## '):
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<h2 style="font-size: 16px; font-weight: bold; margin: 14px 0 6px 0;">{self._escape_html(stripped[3:])}</h2>')
            elif stripped.startswith('### '):
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append(f'<h3 style="font-size: 14px; font-weight: bold; margin: 12px 0 4px 0;">{self._escape_html(stripped[4:])}</h3>')
            elif stripped.startswith('- ') or stripped.startswith('* '):
                if not in_list:
                    html_lines.append('<ul style="margin: 8px 0; padding-left: 24px;">')
                    in_list = True
                html_lines.append(f'<li style="margin: 4px 0;">{self._process_inline(stripped[2:])}</li>')
            elif stripped.startswith(('1. ', '2. ', '3. ', '4. ', '5. ', '6. ', '7. ', '8. ', '9. ')):
                if not in_list:
                    html_lines.append('<ol style="margin: 8px 0; padding-left: 24px;">')
                    in_list = True
                content = stripped[3:] if stripped[1] == '.' else stripped[2:]
                html_lines.append(f'<li style="margin: 4px 0;">{self._process_inline(content)}</li>')
            elif stripped == '---' or stripped == '***':
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append('<hr style="border: none; border-top: 1px solid #e0e0e0; margin: 16px 0;">')
            elif stripped == '':
                if in_list:
                    html_lines.append('</ul>' if html_lines[-1].startswith('<li') else '</ol>')
                    in_list = False
                html_lines.append('<br>')
            else:
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                if stripped:
                    html_lines.append(f'<p style="margin: 8px 0; line-height: 1.6;">{self._process_inline(stripped)}</p>')
        
        if in_list:
            html_lines.append('</ul>')
        
        return ''.join(html_lines)
    
    def _process_inline(self, text: str) -> str:
        text = self._escape_html(text)
        
        import re
        
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
        text = re.sub(r'`(.+?)`', r'<code style="background-color: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-family: monospace;">\1</code>', text)
        text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2" style="color: #3498db; text-decoration: none;">\1</a>', text)
        
        return text
    
    def _escape_html(self, text: str) -> str:
        return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    
    def get_current_document(self) -> Optional[Document]:
        return self._current_document
    
    def clear(self):
        self._current_document = None
        self.title_label.clear()
        self.type_icon.clear()
        self.meta_label.clear()
        self.content_text.clear()
        self.stack.setCurrentWidget(self.empty_state)
