from typing import List, Optional
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QScrollArea
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from models import Tag
from ui.styles import Colors


class TagWidget(QWidget):
    remove_clicked = Signal(int)
    clicked = Signal(int)
    
    def __init__(self, tag: Tag, removable: bool = False, parent=None):
        super().__init__(parent)
        self.tag = tag
        self._setup_ui(removable)
    
    def _setup_ui(self, removable: bool):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        self.tag_label = QLabel(self.tag.name)
        self.tag_label.setStyleSheet(f"""
            background-color: {self.tag.color};
            color: white;
            border-radius: 10px;
            padding: 2px 10px;
            font-size: 9pt;
        """)
        self.tag_label.setCursor(Qt.PointingHandCursor)
        layout.addWidget(self.tag_label)
        
        if removable:
            remove_btn = QPushButton("×")
            remove_btn.setFixedSize(16, 16)
            remove_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: white;
                    border: none;
                    font-size: 12px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: rgba(255, 255, 255, 0.3);
                    border-radius: 8px;
                }}
            """)
            remove_btn.clicked.connect(lambda: self.remove_clicked.emit(self.tag.id))
            layout.addWidget(remove_btn)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.tag.id)
        super().mousePressEvent(event)


class TagListWidget(QWidget):
    tag_clicked = Signal(int)
    tag_removed = Signal(int)
    
    def __init__(self, removable: bool = False, parent=None):
        super().__init__(parent)
        self._removable = removable
        self._tags: List[Tag] = []
        self._setup_ui()
    
    def _setup_ui(self):
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        self.scroll_area.setStyleSheet("background-color: transparent;")
        
        self.container = QWidget()
        self.container.setStyleSheet("background-color: transparent;")
        
        self.layout = QVBoxLayout(self.container)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(4)
        self.layout.addStretch()
        
        self.scroll_area.setWidget(self.container)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.scroll_area)
    
    def set_tags(self, tags: List[Tag]):
        self._tags = tags
        self._refresh_tags()
    
    def add_tag(self, tag: Tag):
        if tag not in self._tags:
            self._tags.append(tag)
            self._refresh_tags()
    
    def remove_tag(self, tag_id: int):
        self._tags = [t for t in self._tags if t.id != tag_id]
        self._refresh_tags()
    
    def clear_tags(self):
        self._tags = []
        self._refresh_tags()
    
    def get_tags(self) -> List[Tag]:
        return self._tags
    
    def _refresh_tags(self):
        while self.layout.count() > 1:
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        for tag in self._tags:
            tag_widget = TagWidget(tag, self._removable)
            tag_widget.clicked.connect(self.tag_clicked.emit)
            tag_widget.remove_clicked.connect(self._on_tag_removed)
            self.layout.insertWidget(self.layout.count() - 1, tag_widget)
    
    def _on_tag_removed(self, tag_id: int):
        self.remove_tag(tag_id)
        self.tag_removed.emit(tag_id)
