from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QSpacerItem, QSizePolicy
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ui.styles import Colors


class EmptyState(QWidget):
    action_clicked = Signal()
    
    def __init__(
        self, 
        title: str = "暂无内容",
        description: str = "",
        icon: str = "📄",
        action_text: str = "",
        parent=None
    ):
        super().__init__(parent)
        self.setObjectName("EmptyState")
        self._setup_ui(title, description, icon, action_text)
    
    def _setup_ui(self, title: str, description: str, icon: str, action_text: str):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)
        
        icon_label = QLabel(icon)
        icon_label.setObjectName("EmptyIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(48)
        icon_label.setFont(icon_font)
        layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setObjectName("EmptyTitle")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        if description:
            desc_label = QLabel(description)
            desc_label.setObjectName("EmptyDescription")
            desc_label.setAlignment(Qt.AlignCenter)
            desc_label.setWordWrap(True)
            desc_label.setMaximumWidth(300)
            layout.addWidget(desc_label)
        
        if action_text:
            action_btn = QPushButton(action_text)
            action_btn.setObjectName("PrimaryButton")
            action_btn.clicked.connect(self.action_clicked.emit)
            layout.addSpacing(8)
            layout.addWidget(action_btn, alignment=Qt.AlignCenter)
        
        spacer_top = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        spacer_bottom = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        layout.insertSpacerItem(0, spacer_top)
        layout.addSpacerItem(spacer_bottom)
    
    def set_title(self, title: str):
        for child in self.findChildren(QLabel):
            if child.objectName() == "EmptyTitle":
                child.setText(title)
                break
    
    def set_description(self, description: str):
        for child in self.findChildren(QLabel):
            if child.objectName() == "EmptyDescription":
                child.setText(description)
                break
