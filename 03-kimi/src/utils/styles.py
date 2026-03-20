from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette, QFont


class AppStyles:
    PRIMARY_COLOR = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"
    SECONDARY_COLOR = "#64748B"
    SUCCESS_COLOR = "#10B981"
    WARNING_COLOR = "#F59E0B"
    ERROR_COLOR = "#EF4444"
    
    BG_PRIMARY = "#FFFFFF"
    BG_SECONDARY = "#F8FAFC"
    BG_TERTIARY = "#F1F5F9"
    BG_SIDEBAR = "#FAFBFC"
    
    TEXT_PRIMARY = "#1E293B"
    TEXT_SECONDARY = "#64748B"
    TEXT_MUTED = "#94A3B8"
    
    BORDER_COLOR = "#E2E8F0"
    BORDER_LIGHT = "#F1F5F9"
    
    ACCENT_COLORS = [
        "#EF4444", "#F97316", "#F59E0B", "#84CC16",
        "#10B981", "#06B6D4", "#3B82F6", "#6366F1",
        "#8B5CF6", "#A855F7", "#EC4899", "#F43F5E"
    ]

    @classmethod
    def get_stylesheet(cls) -> str:
        return f"""
        QMainWindow {{
            background-color: {cls.BG_PRIMARY};
        }}
        
        QWidget {{
            font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
            font-size: 13px;
            color: {cls.TEXT_PRIMARY};
        }}
        
        QSplitter::handle {{
            background-color: {cls.BORDER_COLOR};
        }}
        
        QSplitter::handle:horizontal {{
            width: 1px;
        }}
        
        QSplitter::handle:vertical {{
            height: 1px;
        }}
        
        /* Sidebar */
        #sidebar {{
            background-color: {cls.BG_SIDEBAR};
            border-right: 1px solid {cls.BORDER_COLOR};
        }}
        
        #sidebarTitle {{
            font-size: 11px;
            font-weight: 600;
            color: {cls.TEXT_MUTED};
            text-transform: uppercase;
            letter-spacing: 0.5px;
            padding: 8px 12px;
        }}
        
        /* Tree View */
        QTreeView {{
            background-color: transparent;
            border: none;
            outline: none;
            padding: 4px;
        }}
        
        QTreeView::item {{
            padding: 6px 8px;
            border-radius: 4px;
            margin: 1px 0;
        }}
        
        QTreeView::item:hover {{
            background-color: {cls.BG_TERTIARY};
        }}
        
        QTreeView::item:selected {{
            background-color: {cls.BG_TERTIARY};
            color: {cls.PRIMARY_COLOR};
        }}
        
        QTreeView::branch {{
            padding-left: 4px;
        }}
        
        QTreeView::branch:has-children:!has-siblings:closed,
        QTreeView::branch:closed:has-children:has-siblings {{
            image: none;
        }}
        
        QTreeView::branch:open:has-children:!has-siblings,
        QTreeView::branch:open:has-children:has-siblings {{
            image: none;
        }}
        
        /* List View */
        QListView {{
            background-color: transparent;
            border: none;
            outline: none;
            padding: 4px;
        }}
        
        QListView::item {{
            padding: 10px 12px;
            border-radius: 6px;
            margin: 2px 4px;
            border: 1px solid transparent;
        }}
        
        QListView::item:hover {{
            background-color: {cls.BG_TERTIARY};
            border-color: {cls.BORDER_COLOR};
        }}
        
        QListView::item:selected {{
            background-color: {cls.BG_TERTIARY};
            border-color: {cls.PRIMARY_COLOR};
        }}
        
        /* ScrollBar */
        QScrollBar:vertical {{
            background-color: transparent;
            width: 8px;
            margin: 0;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {cls.TEXT_MUTED};
            border-radius: 4px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {cls.TEXT_SECONDARY};
        }}
        
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        
        QScrollBar:horizontal {{
            background-color: transparent;
            height: 8px;
            margin: 0;
        }}
        
        QScrollBar::handle:horizontal {{
            background-color: {cls.TEXT_MUTED};
            border-radius: 4px;
            min-width: 30px;
        }}
        
        /* Buttons */
        QPushButton {{
            background-color: {cls.BG_TERTIARY};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: 500;
        }}
        
        QPushButton:hover {{
            background-color: {cls.BG_SECONDARY};
            border-color: {cls.TEXT_MUTED};
        }}
        
        QPushButton:pressed {{
            background-color: {cls.BORDER_COLOR};
        }}
        
        QPushButton#primaryButton {{
            background-color: {cls.PRIMARY_COLOR};
            color: white;
            border-color: {cls.PRIMARY_COLOR};
        }}
        
        QPushButton#primaryButton:hover {{
            background-color: {cls.PRIMARY_HOVER};
            border-color: {cls.PRIMARY_HOVER};
        }}
        
        QPushButton#iconButton {{
            background-color: transparent;
            border: none;
            padding: 6px;
            border-radius: 4px;
        }}
        
        QPushButton#iconButton:hover {{
            background-color: {cls.BG_TERTIARY};
        }}
        
        /* Line Edit */
        QLineEdit {{
            background-color: {cls.BG_PRIMARY};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            padding: 8px 12px;
        }}
        
        QLineEdit:focus {{
            border-color: {cls.PRIMARY_COLOR};
        }}
        
        /* Text Edit */
        QTextEdit {{
            background-color: {cls.BG_PRIMARY};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            padding: 8px;
            line-height: 1.6;
        }}
        
        QTextEdit:focus {{
            border-color: {cls.PRIMARY_COLOR};
        }}
        
        /* ComboBox */
        QComboBox {{
            background-color: {cls.BG_PRIMARY};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            padding: 6px 12px;
            min-width: 80px;
        }}
        
        QComboBox:hover {{
            border-color: {cls.TEXT_MUTED};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 24px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {cls.BG_PRIMARY};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            selection-background-color: {cls.BG_TERTIARY};
        }}
        
        /* Menu */
        QMenu {{
            background-color: {cls.BG_PRIMARY};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            padding: 4px;
        }}
        
        QMenu::item {{
            padding: 8px 24px;
            border-radius: 4px;
        }}
        
        QMenu::item:selected {{
            background-color: {cls.BG_TERTIARY};
        }}
        
        QMenu::separator {{
            height: 1px;
            background-color: {cls.BORDER_COLOR};
            margin: 4px 8px;
        }}
        
        /* Tab Widget */
        QTabWidget::pane {{
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            background-color: {cls.BG_PRIMARY};
        }}
        
        QTabBar::tab {{
            background-color: transparent;
            border: none;
            padding: 8px 16px;
            margin-right: 4px;
            border-radius: 4px;
        }}
        
        QTabBar::tab:hover {{
            background-color: {cls.BG_TERTIARY};
        }}
        
        QTabBar::tab:selected {{
            background-color: {cls.BG_TERTIARY};
            color: {cls.PRIMARY_COLOR};
            font-weight: 500;
        }}
        
        /* Tag */
        #tagLabel {{
            background-color: {cls.BG_TERTIARY};
            color: {cls.TEXT_SECONDARY};
            border-radius: 12px;
            padding: 4px 12px;
            font-size: 12px;
        }}
        
        /* Empty State */
        #emptyState {{
            background-color: transparent;
        }}
        
        #emptyStateTitle {{
            font-size: 18px;
            font-weight: 600;
            color: {cls.TEXT_PRIMARY};
        }}
        
        #emptyStateText {{
            font-size: 14px;
            color: {cls.TEXT_SECONDARY};
        }}
        """

    @classmethod
    def get_markdown_css(cls) -> str:
        return f"""
        <style>
        body {{
            font-family: "Segoe UI", "Microsoft YaHei", -apple-system, sans-serif;
            font-size: 15px;
            line-height: 1.8;
            color: {cls.TEXT_PRIMARY};
            max-width: 800px;
            margin: 0 auto;
            padding: 40px;
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            font-weight: 600;
            line-height: 1.3;
            margin-top: 2em;
            margin-bottom: 0.8em;
            color: {cls.TEXT_PRIMARY};
        }}
        
        h1 {{ font-size: 2em; border-bottom: 2px solid {cls.BORDER_COLOR}; padding-bottom: 0.3em; }}
        h2 {{ font-size: 1.5em; border-bottom: 1px solid {cls.BORDER_COLOR}; padding-bottom: 0.3em; }}
        h3 {{ font-size: 1.25em; }}
        h4 {{ font-size: 1.1em; }}
        
        p {{
            margin-bottom: 1.2em;
        }}
        
        a {{
            color: {cls.PRIMARY_COLOR};
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        code {{
            background-color: {cls.BG_TERTIARY};
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Consolas", "Monaco", monospace;
            font-size: 0.9em;
        }}
        
        pre {{
            background-color: {cls.BG_SECONDARY};
            padding: 16px;
            border-radius: 8px;
            overflow-x: auto;
            border: 1px solid {cls.BORDER_COLOR};
        }}
        
        pre code {{
            background-color: transparent;
            padding: 0;
        }}
        
        blockquote {{
            border-left: 4px solid {cls.PRIMARY_COLOR};
            margin: 1.5em 0;
            padding: 0.5em 1em;
            background-color: {cls.BG_SECONDARY};
            color: {cls.TEXT_SECONDARY};
        }}
        
        ul, ol {{
            padding-left: 2em;
            margin-bottom: 1.2em;
        }}
        
        li {{
            margin-bottom: 0.4em;
        }}
        
        table {{
            border-collapse: collapse;
            width: 100%;
            margin-bottom: 1.2em;
        }}
        
        th, td {{
            border: 1px solid {cls.BORDER_COLOR};
            padding: 8px 12px;
            text-align: left;
        }}
        
        th {{
            background-color: {cls.BG_SECONDARY};
            font-weight: 600;
        }}
        
        tr:nth-child(even) {{
            background-color: {cls.BG_SECONDARY};
        }}
        
        img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }}
        
        hr {{
            border: none;
            border-top: 1px solid {cls.BORDER_COLOR};
            margin: 2em 0;
        }}
        
        .highlight {{
            background-color: #FEF3C7;
            padding: 2px 0;
        }}
        </style>
        """
