from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class Colors:
    PRIMARY = "#2c3e50"
    PRIMARY_LIGHT = "#34495e"
    PRIMARY_DARK = "#1a252f"
    
    ACCENT = "#3498db"
    ACCENT_LIGHT = "#5dade2"
    ACCENT_DARK = "#2980b9"
    
    SUCCESS = "#27ae60"
    WARNING = "#f39c12"
    ERROR = "#e74c3c"
    
    BACKGROUND = "#ffffff"
    BACKGROUND_ALT = "#f8f9fa"
    BACKGROUND_DARK = "#ecf0f1"
    
    TEXT_PRIMARY = "#2c3e50"
    TEXT_SECONDARY = "#7f8c8d"
    TEXT_MUTED = "#95a5a6"
    TEXT_LIGHT = "#bdc3c7"
    
    BORDER = "#e0e0e0"
    BORDER_LIGHT = "#f0f0f0"
    BORDER_DARK = "#d0d0d0"
    
    SIDEBAR_BG = "#f5f6f7"
    SIDEBAR_ITEM_HOVER = "#e8e9ea"
    SIDEBAR_ITEM_SELECTED = "#e0e4e7"
    
    TAG_COLORS = [
        "#3498db", "#2ecc71", "#e74c3c", "#f39c12", "#9b59b6",
        "#1abc9c", "#e67e22", "#34495e", "#16a085", "#c0392b"
    ]


class Fonts:
    @staticmethod
    def get_default_font() -> QFont:
        font = QFont()
        font.setFamily("Microsoft YaHei" if QApplication.instance() else "Segoe UI")
        font.setPointSize(9)
        return font
    
    @staticmethod
    def get_title_font() -> QFont:
        font = Fonts.get_default_font()
        font.setPointSize(14)
        font.setBold(True)
        return font
    
    @staticmethod
    def get_subtitle_font() -> QFont:
        font = Fonts.get_default_font()
        font.setPointSize(11)
        font.setBold(True)
        return font
    
    @staticmethod
    def get_small_font() -> QFont:
        font = Fonts.get_default_font()
        font.setPointSize(8)
        return font


class Stylesheet:
    MAIN_WINDOW = f"""
        QMainWindow {{
            background-color: {Colors.BACKGROUND};
        }}
    """
    
    SIDEBAR = f"""
        QWidget#Sidebar {{
            background-color: {Colors.SIDEBAR_BG};
            border-right: 1px solid {Colors.BORDER};
        }}
        
        QLabel#SectionTitle {{
            color: {Colors.TEXT_SECONDARY};
            font-size: 11px;
            font-weight: bold;
            padding: 8px 12px 4px 12px;
        }}
        
        QPushButton#CategoryButton {{
            background-color: transparent;
            border: none;
            text-align: left;
            padding: 8px 12px;
            color: {Colors.TEXT_PRIMARY};
            font-size: 9pt;
        }}
        
        QPushButton#CategoryButton:hover {{
            background-color: {Colors.SIDEBAR_ITEM_HOVER};
        }}
        
        QPushButton#CategoryButton:selected {{
            background-color: {Colors.SIDEBAR_ITEM_SELECTED};
        }}
        
        QPushButton#CategoryButton:checked {{
            background-color: {Colors.SIDEBAR_ITEM_SELECTED};
            border-left: 3px solid {Colors.ACCENT};
        }}
        
        QTreeWidget {{
            background-color: transparent;
            border: none;
            outline: none;
        }}
        
        QTreeWidget::item {{
            padding: 6px 8px;
            border-radius: 4px;
        }}
        
        QTreeWidget::item:hover {{
            background-color: {Colors.SIDEBAR_ITEM_HOVER};
        }}
        
        QTreeWidget::item:selected {{
            background-color: {Colors.SIDEBAR_ITEM_SELECTED};
            color: {Colors.TEXT_PRIMARY};
        }}
        
        QTreeWidget::branch {{
            background-color: transparent;
        }}
    """
    
    READER = f"""
        QWidget#Reader {{
            background-color: {Colors.BACKGROUND};
        }}
        
        QTextEdit#ContentArea {{
            background-color: {Colors.BACKGROUND};
            border: none;
            padding: 20px;
            font-size: 10pt;
            line-height: 1.6;
            color: {Colors.TEXT_PRIMARY};
        }}
        
        QLabel#TitleLabel {{
            font-size: 18px;
            font-weight: bold;
            color: {Colors.TEXT_PRIMARY};
            padding: 16px 20px 8px 20px;
        }}
        
        QLabel#MetaLabel {{
            font-size: 9pt;
            color: {Colors.TEXT_SECONDARY};
            padding: 0px 20px 12px 20px;
        }}
    """
    
    INFO_PANEL = f"""
        QWidget#InfoPanel {{
            background-color: {Colors.BACKGROUND_ALT};
            border-left: 1px solid {Colors.BORDER};
        }}
        
        QLabel#PanelTitle {{
            font-size: 11px;
            font-weight: bold;
            color: {Colors.TEXT_SECONDARY};
            padding: 12px 16px 8px 16px;
        }}
        
        QTextEdit#NotesEdit {{
            background-color: {Colors.BACKGROUND};
            border: 1px solid {Colors.BORDER};
            border-radius: 4px;
            padding: 8px;
            font-size: 9pt;
        }}
        
        QTextEdit#NotesEdit:focus {{
            border-color: {Colors.ACCENT};
        }}
    """
    
    TAG = f"""
        QLabel#TagLabel {{
            background-color: {Colors.ACCENT};
            color: white;
            border-radius: 10px;
            padding: 2px 10px;
            font-size: 9pt;
        }}
    """
    
    BUTTON = f"""
        QPushButton#PrimaryButton {{
            background-color: {Colors.ACCENT};
            color: white;
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-size: 9pt;
        }}
        
        QPushButton#PrimaryButton:hover {{
            background-color: {Colors.ACCENT_DARK};
        }}
        
        QPushButton#PrimaryButton:pressed {{
            background-color: {Colors.ACCENT_LIGHT};
        }}
        
        QPushButton#SecondaryButton {{
            background-color: transparent;
            color: {Colors.TEXT_PRIMARY};
            border: 1px solid {Colors.BORDER};
            border-radius: 4px;
            padding: 8px 16px;
            font-size: 9pt;
        }}
        
        QPushButton#SecondaryButton:hover {{
            background-color: {Colors.BACKGROUND_DARK};
            border-color: {Colors.BORDER_DARK};
        }}
        
        QPushButton#IconButton {{
            background-color: transparent;
            border: none;
            padding: 4px;
        }}
        
        QPushButton#IconButton:hover {{
            background-color: {Colors.BACKGROUND_DARK};
            border-radius: 4px;
        }}
    """
    
    INPUT = f"""
        QLineEdit {{
            background-color: {Colors.BACKGROUND};
            border: 1px solid {Colors.BORDER};
            border-radius: 4px;
            padding: 8px 12px;
            font-size: 9pt;
            color: {Colors.TEXT_PRIMARY};
        }}
        
        QLineEdit:focus {{
            border-color: {Colors.ACCENT};
        }}
        
        QLineEdit:disabled {{
            background-color: {Colors.BACKGROUND_DARK};
            color: {Colors.TEXT_MUTED};
        }}
        
        QTextEdit {{
            background-color: {Colors.BACKGROUND};
            border: 1px solid {Colors.BORDER};
            border-radius: 4px;
            padding: 8px;
            font-size: 9pt;
            color: {Colors.TEXT_PRIMARY};
        }}
        
        QTextEdit:focus {{
            border-color: {Colors.ACCENT};
        }}
    """
    
    SCROLLBAR = f"""
        QScrollBar:vertical {{
            background-color: transparent;
            width: 8px;
            margin: 0px;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {Colors.BORDER_DARK};
            border-radius: 4px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {Colors.TEXT_MUTED};
        }}
        
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{
            background-color: transparent;
        }}
    """
    
    DIALOG = f"""
        QDialog {{
            background-color: {Colors.BACKGROUND};
        }}
        
        QLabel#DialogTitle {{
            font-size: 14px;
            font-weight: bold;
            color: {Colors.TEXT_PRIMARY};
        }}
    """
    
    EMPTY_STATE = f"""
        QWidget#EmptyState {{
            background-color: {Colors.BACKGROUND};
        }}
        
        QLabel#EmptyIcon {{
            font-size: 48px;
            color: {Colors.TEXT_LIGHT};
        }}
        
        QLabel#EmptyTitle {{
            font-size: 14px;
            font-weight: bold;
            color: {Colors.TEXT_SECONDARY};
        }}
        
        QLabel#EmptyDescription {{
            font-size: 10pt;
            color: {Colors.TEXT_MUTED};
        }}
    """
    
    MENU = f"""
        QMenu {{
            background-color: {Colors.BACKGROUND};
            border: 1px solid {Colors.BORDER};
            padding: 4px 0px;
        }}
        
        QMenu::item {{
            padding: 6px 32px 6px 20px;
            color: {Colors.TEXT_PRIMARY};
        }}
        
        QMenu::item:selected {{
            background-color: {Colors.SIDEBAR_ITEM_SELECTED};
        }}
        
        QMenu::separator {{
            height: 1px;
            background-color: {Colors.BORDER};
            margin: 4px 8px;
        }}
    """
    
    TOOLTIP = f"""
        QToolTip {{
            background-color: {Colors.PRIMARY_DARK};
            color: white;
            border: none;
            padding: 4px 8px;
            border-radius: 4px;
        }}
    """
    
    @classmethod
    def get_application_stylesheet(cls) -> str:
        return "\n".join([
            cls.MAIN_WINDOW,
            cls.SIDEBAR,
            cls.READER,
            cls.INFO_PANEL,
            cls.TAG,
            cls.BUTTON,
            cls.INPUT,
            cls.SCROLLBAR,
            cls.DIALOG,
            cls.EMPTY_STATE,
            cls.MENU,
            cls.TOOLTIP,
        ])


def apply_stylesheet(app: QApplication):
    app.setStyleSheet(Stylesheet.get_application_stylesheet())
    app.setFont(Fonts.get_default_font())
