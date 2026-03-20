import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "knowledge_base.db"
INDEX_DIR = DATA_DIR / "whoosh_index"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(INDEX_DIR, exist_ok=True)

DATABASE_URL = f"sqlite:///{DB_PATH}"

SUPPORTED_EXTENSIONS = {
    ".md": "markdown",
    ".txt": "text",
    ".pdf": "pdf"
}

UI_CONFIG = {
    "window_title": "本地知识库",
    "window_size": (1400, 900),
    "min_window_size": (1000, 700),
    "sidebar_width": 280,
    "info_panel_width": 320,
}

STYLE = """
QMainWindow {
    background-color: #f5f5f5;
}

QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 14px;
}

QSplitter::handle {
    background-color: #e0e0e0;
    width: 1px;
}

QTreeView, QListView {
    background-color: #ffffff;
    border: none;
    selection-background-color: #e3f2fd;
    selection-color: #1976d2;
    alternate-background-color: #fafafa;
}

QTreeView::item:hover, QListView::item:hover {
    background-color: #f5f5f5;
}

QTextEdit, QPlainTextEdit {
    background-color: #ffffff;
    border: none;
    selection-background-color: #bbdefb;
}

QPushButton {
    background-color: #1976d2;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #1565c0;
}

QPushButton:pressed {
    background-color: #0d47a1;
}

QLineEdit {
    padding: 8px 12px;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    background-color: #ffffff;
}

QLineEdit:focus {
    border-color: #1976d2;
    outline: none;
}

QTabWidget::pane {
    border: 1px solid #e0e0e0;
    background-color: #ffffff;
}

QTabBar::tab {
    padding: 8px 16px;
    background-color: #f5f5f5;
    border: 1px solid #e0e0e0;
    border-bottom: none;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #ffffff;
    border-bottom: 2px solid #1976d2;
}

QStatusBar {
    background-color: #f5f5f5;
    color: #666666;
    border-top: 1px solid #e0e0e0;
}

QMenuBar {
    background-color: #ffffff;
    border-bottom: 1px solid #e0e0e0;
}

QMenuBar::item {
    padding: 8px 16px;
    background-color: transparent;
}

QMenuBar::item:selected {
    background-color: #e3f2fd;
}

QMenu {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
}

QMenu::item {
    padding: 8px 24px;
}

QMenu::item:selected {
    background-color: #e3f2fd;
}

QLabel {
    color: #333333;
}

QScrollBar:vertical {
    width: 8px;
    background-color: #f5f5f5;
}

QScrollBar::handle:vertical {
    background-color: #bdbdbd;
    border-radius: 4px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9e9e9e;
}

QScrollBar:horizontal {
    height: 8px;
    background-color: #f5f5f5;
}

QScrollBar::handle:horizontal {
    background-color: #bdbdbd;
    border-radius: 4px;
    min-width: 20px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #9e9e9e;
}
"""
