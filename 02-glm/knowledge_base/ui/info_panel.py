from typing import Optional, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, 
    QPushButton, QScrollArea, QFrame, QStackedWidget
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from models import Document, Tag
from core import Database
from ui.styles import Colors
from ui.widgets import TagListWidget, EmptyState


class InfoPanel(QWidget):
    notes_changed = Signal(str)
    summary_changed = Signal(str)
    tag_added = Signal(Tag)
    tag_removed = Signal(int)
    favorite_toggled = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = Database()
        self._current_document: Optional[Document] = None
        self._all_tags: List[Tag] = []
        self._setup_ui()
        self._load_tags()
    
    def _setup_ui(self):
        self.setObjectName("InfoPanel")
        self.setMinimumWidth(220)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.stack = QStackedWidget()
        
        self.empty_state = EmptyState(
            title="文档信息",
            description="选择一个文档查看和编辑\n摘要、标签、备注等信息",
            icon="📋"
        )
        self.empty_state.setStyleSheet(f"background-color: {Colors.BACKGROUND_ALT};")
        self.stack.addWidget(self.empty_state)
        
        self.content_widget = QWidget()
        layout = QVBoxLayout(self.content_widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        self.header = QWidget()
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        self.doc_title = QLabel("文档信息")
        self.doc_title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {Colors.TEXT_PRIMARY};")
        self.doc_title.setWordWrap(True)
        header_layout.addWidget(self.doc_title, 1)
        
        self.favorite_btn = QPushButton("☆")
        self.favorite_btn.setObjectName("IconButton")
        self.favorite_btn.setFixedSize(28, 28)
        self.favorite_btn.setToolTip("收藏")
        self.favorite_btn.clicked.connect(self._toggle_favorite)
        header_layout.addWidget(self.favorite_btn)
        
        layout.addWidget(self.header)
        
        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setStyleSheet(f"background-color: {Colors.BORDER};")
        layout.addWidget(line1)
        
        summary_header = QWidget()
        summary_header_layout = QHBoxLayout(summary_header)
        summary_header_layout.setContentsMargins(0, 0, 0, 0)
        
        summary_label = QLabel("摘要")
        summary_label.setObjectName("PanelTitle")
        summary_header_layout.addWidget(summary_label)
        
        summary_header_layout.addStretch()
        
        self.summary_char_count = QLabel("0/500")
        self.summary_char_count.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 9pt;")
        summary_header_layout.addWidget(self.summary_char_count)
        
        layout.addWidget(summary_header)
        
        self.summary_edit = QTextEdit()
        self.summary_edit.setObjectName("NotesEdit")
        self.summary_edit.setPlaceholderText("为这篇文档添加简短摘要，方便快速了解内容要点...")
        self.summary_edit.setMaximumHeight(120)
        self.summary_edit.textChanged.connect(self._on_summary_changed)
        layout.addWidget(self.summary_edit)
        
        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setStyleSheet(f"background-color: {Colors.BORDER};")
        layout.addWidget(line2)
        
        tags_header = QWidget()
        tags_layout = QHBoxLayout(tags_header)
        tags_layout.setContentsMargins(0, 0, 0, 0)
        
        tags_label = QLabel("标签")
        tags_label.setObjectName("PanelTitle")
        tags_layout.addWidget(tags_label)
        
        tags_layout.addStretch()
        
        add_tag_btn = QPushButton("+ 添加")
        add_tag_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.ACCENT};
                border: none;
                font-size: 9pt;
                padding: 2px 4px;
            }}
            QPushButton:hover {{
                color: {Colors.ACCENT_DARK};
            }}
        """)
        add_tag_btn.clicked.connect(self._add_tag)
        tags_layout.addWidget(add_tag_btn)
        
        layout.addWidget(tags_header)
        
        self.tag_container = QWidget()
        self.tag_container.setStyleSheet(f"background-color: {Colors.BACKGROUND}; border-radius: 4px; padding: 8px;")
        self.tag_layout = QHBoxLayout(self.tag_container)
        self.tag_layout.setContentsMargins(8, 8, 8, 8)
        self.tag_layout.setSpacing(4)
        
        self.tag_list = TagListWidget(removable=True)
        self.tag_list.setMinimumHeight(30)
        self.tag_list.tag_removed.connect(self._on_tag_removed)
        self.tag_layout.addWidget(self.tag_list)
        
        self.no_tags_label = QLabel("暂无标签")
        self.no_tags_label.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 9pt; padding: 4px;")
        self.tag_layout.addWidget(self.no_tags_label)
        self.tag_layout.addStretch()
        
        layout.addWidget(self.tag_container)
        
        line3 = QFrame()
        line3.setFrameShape(QFrame.HLine)
        line3.setStyleSheet(f"background-color: {Colors.BORDER};")
        layout.addWidget(line3)
        
        notes_header = QWidget()
        notes_header_layout = QHBoxLayout(notes_header)
        notes_header_layout.setContentsMargins(0, 0, 0, 0)
        
        notes_label = QLabel("备注")
        notes_label.setObjectName("PanelTitle")
        notes_header_layout.addWidget(notes_label)
        
        notes_header_layout.addStretch()
        
        self.notes_char_count = QLabel("0 字")
        self.notes_char_count.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 9pt;")
        notes_header_layout.addWidget(self.notes_char_count)
        
        layout.addWidget(notes_header)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setObjectName("NotesEdit")
        self.notes_edit.setPlaceholderText("记录阅读心得、思考笔记...")
        self.notes_edit.textChanged.connect(self._on_notes_changed)
        layout.addWidget(self.notes_edit, 1)
        
        self.stack.addWidget(self.content_widget)
        main_layout.addWidget(self.stack)
        
        self.stack.setCurrentWidget(self.empty_state)
    
    def _load_tags(self):
        self._all_tags = self.db.get_all_tags()
    
    def set_document(self, document: Optional[Document]):
        self._current_document = document
        
        if document is None:
            self.stack.setCurrentWidget(self.empty_state)
            return
        
        self.doc_title.setText(document.title[:40] + "..." if len(document.title) > 40 else document.title)
        
        self.summary_edit.blockSignals(True)
        self.summary_edit.setPlainText(document.summary)
        self.summary_edit.blockSignals(False)
        self._update_summary_count()
        
        self.notes_edit.blockSignals(True)
        self.notes_edit.setPlainText(document.notes)
        self.notes_edit.blockSignals(False)
        self._update_notes_count()
        
        self.tag_list.set_tags(document.tags)
        self._update_tags_display(document.tags)
        
        self._update_favorite_button(document.is_favorite)
        
        self.stack.setCurrentWidget(self.content_widget)
    
    def _update_tags_display(self, tags: List[Tag]):
        if tags:
            self.no_tags_label.hide()
            self.tag_list.show()
        else:
            self.no_tags_label.show()
            self.tag_list.hide()
    
    def _update_summary_count(self):
        count = len(self.summary_edit.toPlainText())
        self.summary_char_count.setText(f"{count}/500")
        if count > 500:
            self.summary_char_count.setStyleSheet(f"color: {Colors.ERROR}; font-size: 9pt;")
        else:
            self.summary_char_count.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 9pt;")
    
    def _update_notes_count(self):
        count = len(self.notes_edit.toPlainText())
        self.notes_char_count.setText(f"{count} 字")
    
    def _update_favorite_button(self, is_favorite: bool):
        if is_favorite:
            self.favorite_btn.setText("★")
            self.favorite_btn.setStyleSheet(f"color: {Colors.WARNING}; font-size: 18px;")
        else:
            self.favorite_btn.setText("☆")
            self.favorite_btn.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 18px;")
    
    def _toggle_favorite(self):
        if self._current_document:
            self.favorite_toggled.emit()
    
    def _on_summary_changed(self):
        if self._current_document:
            self._update_summary_count()
            self.summary_changed.emit(self.summary_edit.toPlainText())
    
    def _on_notes_changed(self):
        if self._current_document:
            self._update_notes_count()
            self.notes_changed.emit(self.notes_edit.toPlainText())
    
    def _add_tag(self):
        if not self._current_document:
            return
        
        from PySide6.QtWidgets import QInputDialog
        
        existing_names = [tag.name for tag in self._all_tags]
        
        name, ok = QInputDialog.getText(
            self, "添加标签", 
            "输入标签名称:",
            text=""
        )
        
        if ok and name.strip():
            tag_name = name.strip()
            
            existing_tag = next((t for t in self._all_tags if t.name.lower() == tag_name.lower()), None)
            
            if existing_tag:
                if existing_tag not in self._current_document.tags:
                    self.tag_added.emit(existing_tag)
                    self._update_tags_display(self._current_document.tags + [existing_tag])
            else:
                new_tag = Tag(name=tag_name)
                self.db.add_tag(new_tag)
                self._all_tags.append(new_tag)
                self.tag_added.emit(new_tag)
                self._update_tags_display([new_tag])
    
    def _on_tag_removed(self, tag_id: int):
        if self._current_document:
            self.tag_removed.emit(tag_id)
            remaining_tags = [t for t in self._current_document.tags if t.id != tag_id]
            self._update_tags_display(remaining_tags)
    
    def get_current_document(self) -> Optional[Document]:
        return self._current_document
    
    def refresh_tags(self):
        self._load_tags()
        if self._current_document:
            doc = self.db.get_document(self._current_document.id)
            if doc:
                self.tag_list.set_tags(doc.tags)
                self._update_tags_display(doc.tags)
