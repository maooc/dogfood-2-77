import markdown
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTextBrowser, QPushButton, QScrollArea, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ..utils.styles import AppStyles


class ReaderWidget(QWidget):
    favorite_toggled = Signal(int, bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_doc_id = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 顶部工具栏
        toolbar = QWidget()
        toolbar.setObjectName("readerToolbar")
        toolbar.setFixedHeight(48)
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(16, 8, 16, 8)
        
        self.title_label = QLabel()
        self.title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        toolbar_layout.addWidget(self.title_label, 1)
        
        self.fav_btn = QPushButton("☆ 收藏")
        self.fav_btn.setObjectName("iconButton")
        self.fav_btn.setCheckable(True)
        self.fav_btn.clicked.connect(self._on_favorite_clicked)
        toolbar_layout.addWidget(self.fav_btn)
        
        layout.addWidget(toolbar)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f"background-color: {AppStyles.BORDER_COLOR};")
        line.setFixedHeight(1)
        layout.addWidget(line)
        
        # 内容区
        self.content_browser = QTextBrowser()
        self.content_browser.setOpenExternalLinks(True)
        self.content_browser.setFrameShape(QFrame.Shape.NoFrame)
        layout.addWidget(self.content_browser)

    def set_document(self, doc):
        self.current_doc_id = doc['id']
        
        # 设置标题
        self.title_label.setText(doc.get('title', '无标题'))
        
        # 设置收藏状态
        is_favorite = bool(doc.get('is_favorite', 0))
        self.fav_btn.setChecked(is_favorite)
        self._update_fav_button(is_favorite)
        
        # 渲染内容
        content = doc.get('content', '')
        content_type = doc.get('content_type', 'markdown')
        
        if content_type == 'markdown':
            html_content = self._render_markdown(content)
        else:
            html_content = self._render_text(content)
        
        self.content_browser.setHtml(html_content)

    def _render_markdown(self, content: str) -> str:
        md = markdown.Markdown(extensions=[
            'fenced_code',
            'tables',
            'toc',
            'nl2br',
        ])
        
        html_body = md.convert(content)
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            {AppStyles.get_markdown_css()}
        </head>
        <body>
            {html_body}
        </body>
        </html>
        """

    def _render_text(self, content: str) -> str:
        escaped_content = content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        escaped_content = escaped_content.replace('\n', '<br>')
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            {AppStyles.get_markdown_css()}
        </head>
        <body>
            <pre style="background: transparent; border: none; padding: 0;">{escaped_content}</pre>
        </body>
        </html>
        """

    def _on_favorite_clicked(self):
        is_favorite = self.fav_btn.isChecked()
        self._update_fav_button(is_favorite)
        if self.current_doc_id:
            self.favorite_toggled.emit(self.current_doc_id, is_favorite)

    def _update_fav_button(self, is_favorite: bool):
        if is_favorite:
            self.fav_btn.setText("★ 已收藏")
            self.fav_btn.setStyleSheet(f"color: {AppStyles.WARNING_COLOR};")
        else:
            self.fav_btn.setText("☆ 收藏")
            self.fav_btn.setStyleSheet("")
