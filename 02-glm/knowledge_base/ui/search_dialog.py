from typing import List, Optional
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QListWidget, QListWidgetItem, QPushButton, QWidget, QFrame,
    QStackedWidget
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core import Searcher, Database
from models import Document
from ui.styles import Colors
from ui.widgets import EmptyState


class SearchDialog(QDialog):
    document_selected = Signal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.searcher = Searcher()
        self.db = Database()
        self._results: List[int] = []
        self._setup_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("搜索")
        self.setMinimumSize(500, 400)
        self.resize(600, 500)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        
        title_label = QLabel("全文搜索")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(8)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索标题、内容、摘要、备注...")
        self.search_input.setMinimumHeight(36)
        self.search_input.returnPressed.connect(self._perform_search)
        search_layout.addWidget(self.search_input, 1)
        
        search_btn = QPushButton("搜索")
        search_btn.setObjectName("PrimaryButton")
        search_btn.setMinimumHeight(36)
        search_btn.setMinimumWidth(80)
        search_btn.clicked.connect(self._perform_search)
        search_layout.addWidget(search_btn)
        
        layout.addWidget(search_container)
        
        self.result_count_label = QLabel()
        self.result_count_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 9pt;")
        layout.addWidget(self.result_count_label)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"background-color: {Colors.BORDER};")
        layout.addWidget(line)
        
        self.stack = QStackedWidget()
        
        self.initial_state = EmptyState(
            title="搜索知识库",
            description="输入关键词搜索文档标题、内容、\n摘要、备注和标签",
            icon="🔍"
        )
        self.stack.addWidget(self.initial_state)
        
        self.result_list = QListWidget()
        self.result_list.setSpacing(4)
        self.result_list.itemDoubleClicked.connect(self._on_item_double_clicked)
        self.result_list.setStyleSheet(f"""
            QListWidget {{
                border: none;
                background-color: transparent;
            }}
            QListWidget::item {{
                padding: 12px;
                border-radius: 4px;
            }}
            QListWidget::item:hover {{
                background-color: {Colors.BACKGROUND_DARK};
            }}
            QListWidget::item:selected {{
                background-color: {Colors.SIDEBAR_ITEM_SELECTED};
                color: {Colors.TEXT_PRIMARY};
            }}
        """)
        self.stack.addWidget(self.result_list)
        
        self.no_result_state = EmptyState(
            title="未找到匹配结果",
            description="尝试使用不同的关键词，\n或检查拼写是否正确",
            icon="🔎"
        )
        self.stack.addWidget(self.no_result_state)
        
        layout.addWidget(self.stack, 1)
        
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.addStretch()
        
        open_btn = QPushButton("打开")
        open_btn.setObjectName("PrimaryButton")
        open_btn.clicked.connect(self._open_selected)
        button_layout.addWidget(open_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("SecondaryButton")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addWidget(button_container)
        
        self.search_input.setFocus()
        self.stack.setCurrentWidget(self.initial_state)
    
    def _perform_search(self):
        query = self.search_input.text().strip()
        if not query:
            self.stack.setCurrentWidget(self.initial_state)
            self.result_count_label.setText("")
            return
        
        results = self.searcher.search(query)
        self._results = [r.document_id for r in results]
        
        self.result_list.clear()
        
        if not results:
            self.stack.setCurrentWidget(self.no_result_state)
            self.result_count_label.setText(f"搜索 \"{query}\" 无结果")
            return
        
        self.result_count_label.setText(f"找到 {len(results)} 个匹配结果")
        self.stack.setCurrentWidget(self.result_list)
        
        for result in results:
            document = self.db.get_document(result.document_id)
            if document:
                item = QListWidgetItem()
                
                type_icons = {
                    'md': '📝',
                    'txt': '📄',
                    'pdf': '📕'
                }
                icon = type_icons.get(document.file_type, '📄')
                
                display_text = f"{icon} {document.title}"
                if document.summary:
                    display_text += f"\n{document.summary[:80]}..."
                
                item.setText(display_text)
                item.setData(Qt.UserRole, document.id)
                
                tooltip = f"标题: {document.title}\n类型: {document.file_type.upper()}"
                if document.tags:
                    tooltip += f"\n标签: {', '.join([t.name for t in document.tags])}"
                item.setToolTip(tooltip)
                
                self.result_list.addItem(item)
    
    def _on_item_double_clicked(self, item: QListWidgetItem):
        doc_id = item.data(Qt.UserRole)
        if doc_id:
            self.document_selected.emit(doc_id)
            self.accept()
    
    def _open_selected(self):
        current_item = self.result_list.currentItem()
        if current_item:
            doc_id = current_item.data(Qt.UserRole)
            if doc_id:
                self.document_selected.emit(doc_id)
                self.accept()
    
    def showEvent(self, event):
        super().showEvent(event)
        self.search_input.setFocus()
        self.search_input.selectAll()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.reject()
        elif event.key() == Qt.Key_Down:
            if self.stack.currentWidget() == self.result_list:
                self.result_list.setFocus()
                if self.result_list.count() > 0:
                    self.result_list.setCurrentRow(0)
        else:
            super().keyPressEvent(event)
