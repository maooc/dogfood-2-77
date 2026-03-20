from PySide6.QtWidgets import (
    QListWidget, QListWidgetItem, QWidget, QVBoxLayout, 
    QLabel, QHBoxLayout, QFrame
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QColor

from ..utils.styles import AppStyles
from ..utils.helpers import format_date, truncate_text


class DocumentListItem(QWidget):
    def __init__(self, doc_data, parent=None):
        super().__init__(parent)
        self.doc_data = doc_data
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        
        # 标题行
        title_layout = QHBoxLayout()
        
        self.title_label = QLabel(self.doc_data.get('title', '无标题'))
        self.title_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        self.title_label.setWordWrap(True)
        title_layout.addWidget(self.title_label, 1)
        
        # 收藏标记
        if self.doc_data.get('is_favorite'):
            fav_label = QLabel("★")
            fav_label.setStyleSheet(f"color: {AppStyles.WARNING_COLOR};")
            title_layout.addWidget(fav_label)
        
        layout.addLayout(title_layout)
        
        # 摘要
        summary = self.doc_data.get('summary', '')
        if summary:
            self.summary_label = QLabel(truncate_text(summary, 80))
            self.summary_label.setWordWrap(True)
            self.summary_label.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 12px;")
            layout.addWidget(self.summary_label)
        
        # 元信息行
        meta_layout = QHBoxLayout()
        
        # 分类
        category = self.doc_data.get('category_name', '')
        if category and category != '未分类':
            cat_label = QLabel(f"📁 {category}")
            cat_label.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 11px;")
            meta_layout.addWidget(cat_label)
        
        meta_layout.addStretch()
        
        # 日期
        updated = self.doc_data.get('updated_at', '')
        if updated:
            date_label = QLabel(format_date(updated))
            date_label.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 11px;")
            meta_layout.addWidget(date_label)
        
        # 字数
        word_count = self.doc_data.get('word_count', 0)
        if word_count:
            count_label = QLabel(f"{word_count} 字")
            count_label.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 11px;")
            meta_layout.addWidget(count_label)
        
        layout.addLayout(meta_layout)
        
        # 标签
        tags = self.doc_data.get('tags', '')
        if tags:
            tags_layout = QHBoxLayout()
            tags_layout.setSpacing(4)
            
            for tag in tags.split(',')[:3]:
                tag = tag.strip()
                if tag:
                    tag_label = QLabel(f"#{tag}")
                    tag_label.setStyleSheet(f"""
                        background-color: {AppStyles.BG_TERTIARY};
                        color: {AppStyles.TEXT_SECONDARY};
                        border-radius: 10px;
                        padding: 2px 8px;
                        font-size: 10px;
                    """)
                    tags_layout.addWidget(tag_label)
            
            tags_layout.addStretch()
            layout.addLayout(tags_layout)


class DocumentListWidget(QListWidget):
    document_selected = Signal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.setSpacing(2)
        self.setUniformItemSizes(False)
        self.itemClicked.connect(self._on_item_clicked)

    def set_documents(self, documents, is_search_results=False):
        self.clear()
        
        for doc in documents:
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, doc['id'])
            
            # 如果是搜索结果，添加高亮
            if is_search_results:
                if 'highlighted_title' in doc:
                    doc['title'] = doc['highlighted_title']
                if 'highlighted_content' in doc:
                    doc['summary'] = doc['highlighted_content']
            
            widget = DocumentListItem(doc)
            item.setSizeHint(widget.sizeHint())
            
            self.addItem(item)
            self.setItemWidget(item, widget)

    def _on_item_clicked(self, item):
        doc_id = item.data(Qt.ItemDataRole.UserRole)
        self.document_selected.emit(doc_id)
