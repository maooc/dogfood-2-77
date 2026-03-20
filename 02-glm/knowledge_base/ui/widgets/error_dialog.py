from typing import Optional
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QDialogButtonBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ui.styles import Colors


class ErrorDialog(QDialog):
    def __init__(
        self, 
        title: str = "错误",
        message: str = "",
        details: str = "",
        icon_type: str = "error",
        parent=None
    ):
        super().__init__(parent)
        self._icon_type = icon_type
        self._setup_ui(title, message, details)
    
    def _setup_ui(self, title: str, message: str, details: str):
        self.setWindowTitle(title)
        self.setMinimumWidth(400)
        self.setMaximumWidth(600)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        header_layout = QHBoxLayout()
        
        icon_map = {
            "error": ("❌", Colors.ERROR),
            "warning": ("⚠️", Colors.WARNING),
            "info": ("ℹ️", Colors.ACCENT),
            "question": ("❓", Colors.ACCENT),
        }
        
        icon_char, icon_color = icon_map.get(self._icon_type, ("❌", Colors.ERROR))
        
        icon_label = QLabel(icon_char)
        icon_label.setStyleSheet(f"font-size: 32px;")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setObjectName("DialogTitle")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        if message:
            msg_label = QLabel(message)
            msg_label.setWordWrap(True)
            msg_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            layout.addWidget(msg_label)
        
        if details:
            details_label = QLabel(details)
            details_label.setWordWrap(True)
            details_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            details_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 9pt;")
            layout.addWidget(details_label)
        
        button_box = QDialogButtonBox()
        
        if self._icon_type == "question":
            yes_btn = QPushButton("是")
            no_btn = QPushButton("否")
            yes_btn.setObjectName("PrimaryButton")
            no_btn.setObjectName("SecondaryButton")
            yes_btn.clicked.connect(self.accept)
            no_btn.clicked.connect(self.reject)
            button_box.addButton(yes_btn, QDialogButtonBox.AcceptRole)
            button_box.addButton(no_btn, QDialogButtonBox.RejectRole)
        else:
            ok_btn = QPushButton("确定")
            ok_btn.setObjectName("PrimaryButton")
            ok_btn.clicked.connect(self.accept)
            button_box.addButton(ok_btn, QDialogButtonBox.AcceptRole)
        
        layout.addWidget(button_box)
    
    def showEvent(self, event):
        super().showEvent(event)
        self.adjustSize()


def show_error(message: str, title: str = "错误", details: str = "", parent=None) -> None:
    dialog = ErrorDialog(title, message, details, "error", parent)
    dialog.exec()


def show_info(message: str, title: str = "信息", details: str = "", parent=None) -> None:
    dialog = ErrorDialog(title, message, details, "info", parent)
    dialog.exec()


def show_warning(message: str, title: str = "警告", details: str = "", parent=None) -> None:
    dialog = ErrorDialog(title, message, details, "warning", parent)
    dialog.exec()


def show_question(message: str, title: str = "确认", details: str = "", parent=None) -> bool:
    dialog = ErrorDialog(title, message, details, "question", parent)
    return dialog.exec() == QDialog.Accepted
