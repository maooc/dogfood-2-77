from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QSplitter,
                               QLabel, QPushButton, QToolBar, QTabWidget, QMessageBox,
                               QTreeWidget, QTreeWidgetItem, QStackedWidget, QFrame)
from PySide6.QtCore import Qt, Signal, QUrl, QSize
from PySide6.QtGui import QTextCursor, QIcon, QAction, QTextDocument
from PySide6.QtWebEngineWidgets import QWebEngineView
import markdown
from app.services import DocumentService

class CenterPanel(QWidget):
    document_updated = Signal(int)
    import_requested = Signal()

    def __init__(self):
        super().__init__()
        self.document_service = DocumentService()
        self.current_document_id = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.toolbar = QToolBar()
        self.toolbar.setIconSize(QSize(16, 16))
        self.setup_toolbar()
        layout.addWidget(self.toolbar)

        self.stacked_widget = QStackedWidget()

        self.empty_widget = self.create_empty_widget()
        self.reading_widget = self.create_reading_widget()

        self.stacked_widget.addWidget(self.empty_widget)
        self.stacked_widget.addWidget(self.reading_widget)

        layout.addWidget(self.stacked_widget)

        self.show_empty_state()

    def create_empty_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignCenter)

        icon_label = QLabel()
        icon_label.setText("📚")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet('font-size: 80px; color: #bdbdbd;')

        text_label = QLabel('暂无文档')
        text_label.setAlignment(Qt.AlignCenter)
        text_label.setStyleSheet('font-size: 18px; color: #757575; margin: 20px 0;')

        hint_label = QLabel('点击左侧分类或导入文档开始使用')
        hint_label.setAlignment(Qt.AlignCenter)
        hint_label.setStyleSheet('font-size: 14px; color: #9e9e9e;')

        import_btn = QPushButton('导入文档')
        import_btn.setMaximumWidth(120)
        import_btn.clicked.connect(self.on_import_clicked)

        layout.addWidget(icon_label)
        layout.addWidget(text_label)
        layout.addWidget(hint_label)
        layout.addWidget(import_btn, 0, Qt.AlignCenter)

        return widget

    def create_reading_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.title_label = QLabel()
        self.title_label.setStyleSheet('''
            QLabel {
                font-size: 20px;
                font-weight: bold;
                padding: 16px 20px;
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
            }
        ''')
        layout.addWidget(self.title_label)

        self.meta_bar = QWidget()
        meta_layout = QHBoxLayout(self.meta_bar)
        meta_layout.setContentsMargins(20, 8, 20, 8)
        meta_layout.setSpacing(20)
        self.meta_bar.setStyleSheet('background-color: #fafafa; border-bottom: 1px solid #e0e0e0;')

        self.category_label = QLabel('分类: -')
        self.read_count_label = QLabel('阅读: 0次')
        self.create_time_label = QLabel('创建: -')

        meta_layout.addWidget(self.category_label)
        meta_layout.addWidget(self.read_count_label)
        meta_layout.addWidget(self.create_time_label)
        meta_layout.addStretch()

        layout.addWidget(self.meta_bar)

        self.content_tabs = QTabWidget()
        self.content_tabs.setTabPosition(QTabWidget.North)

        self.view_tab = QWidget()
        view_layout = QVBoxLayout(self.view_tab)
        view_layout.setContentsMargins(0, 0, 0, 0)

        self.web_view = QWebEngineView()
        self.web_view.setZoomFactor(1.0)
        view_layout.addWidget(self.web_view)

        self.edit_tab = QWidget()
        edit_layout = QVBoxLayout(self.edit_tab)
        edit_layout.setContentsMargins(0, 0, 0, 0)

        self.text_edit = QTextEdit()
        self.text_edit.setAcceptRichText(False)
        edit_layout.addWidget(self.text_edit)

        self.content_tabs.addTab(self.view_tab, '阅读')
        self.content_tabs.addTab(self.edit_tab, '编辑')

        self.content_tabs.currentChanged.connect(self.on_tab_changed)

        layout.addWidget(self.content_tabs)

        return widget

    def setup_toolbar(self):
        self.back_action = QAction(QIcon.fromTheme('go-previous'), '返回', self)
        self.forward_action = QAction(QIcon.fromTheme('go-next'), '前进', self)
        self.favorite_action = QAction(QIcon.fromTheme('non-starred'), '收藏', self)
        self.favorite_action.triggered.connect(self.toggle_favorite)

        self.zoom_in_action = QAction(QIcon.fromTheme('zoom-in'), '放大', self)
        self.zoom_out_action = QAction(QIcon.fromTheme('zoom-out'), '缩小', self)
        self.zoom_in_action.triggered.connect(self.zoom_in)
        self.zoom_out_action.triggered.connect(self.zoom_out)

        self.edit_save_action = QAction(QIcon.fromTheme('document-save'), '保存', self)
        self.edit_save_action.triggered.connect(self.save_edits)
        self.edit_save_action.setVisible(False)

        self.toolbar.addAction(self.back_action)
        self.toolbar.addAction(self.forward_action)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.favorite_action)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.zoom_in_action)
        self.toolbar.addAction(self.zoom_out_action)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.edit_save_action)

    def show_empty_state(self):
        self.stacked_widget.setCurrentWidget(self.empty_widget)
        self.toolbar.setEnabled(False)

    def show_reading_state(self):
        self.stacked_widget.setCurrentWidget(self.reading_widget)
        self.toolbar.setEnabled(True)

    def load_document(self, document_id):
        self.current_document_id = document_id
        doc = self.document_service.get_document(document_id)

        if not doc:
            self.show_empty_state()
            return

        self.show_reading_state()

        self.title_label.setText(doc.title)

        category_name = doc.category.name if doc.category else '未分类'
        self.category_label.setText(f'分类: {category_name}')
        self.read_count_label.setText(f'阅读: {doc.read_count}次')
        self.create_time_label.setText(f'创建: {doc.created_at.strftime("%Y-%m-%d %H:%M")}')

        if doc.is_favorite:
            self.favorite_action.setIcon(QIcon.fromTheme('starred'))
            self.favorite_action.setText('取消收藏')
        else:
            self.favorite_action.setIcon(QIcon.fromTheme('non-starred'))
            self.favorite_action.setText('收藏')

        content = doc.content or ''
        self.text_edit.setPlainText(content)
        self.render_markdown(content)

    def render_markdown(self, content):
        html_template = '''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {
                    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
                    line-height: 1.8;
                    padding: 30px;
                    max-width: 900px;
                    margin: 0 auto;
                    color: #333;
                }
                h1, h2, h3, h4, h5, h6 {
                    margin-top: 1.5em;
                    margin-bottom: 0.5em;
                    font-weight: 600;
                    line-height: 1.2;
                }
                h1 { font-size: 2em; border-bottom: 1px solid #eee; padding-bottom: 0.3em; }
                h2 { font-size: 1.5em; border-bottom: 1px solid #eee; padding-bottom: 0.3em; }
                h3 { font-size: 1.25em; }
                h4 { font-size: 1em; }
                p { margin: 1em 0; }
                pre {
                    background-color: #f6f8fa;
                    border-radius: 6px;
                    padding: 16px;
                    overflow-x: auto;
                }
                code {
                    font-family: Consolas, "Courier New", monospace;
                    font-size: 85%;
                    background-color: rgba(175,184,193,0.2);
                    padding: 0.2em 0.4em;
                    border-radius: 6px;
                }
                pre code {
                    background-color: transparent;
                    padding: 0;
                }
                blockquote {
                    margin: 1em 0;
                    padding: 0 1em;
                    border-left: 0.25em solid #dfe2e5;
                    color: #6a737d;
                }
                ul, ol {
                    padding-left: 2em;
                    margin: 1em 0;
                }
                li { margin: 0.5em 0; }
                a {
                    color: #0366d6;
                    text-decoration: none;
                }
                a:hover {
                    text-decoration: underline;
                }
                img {
                    max-width: 100%;
                    height: auto;
                }
                table {
                    border-collapse: collapse;
                    width: 100%;
                    margin: 1em 0;
                }
                th, td {
                    border: 1px solid #dfe2e5;
                    padding: 8px 16px;
                    text-align: left;
                }
                th {
                    background-color: #f6f8fa;
                    font-weight: 600;
                }
                em {
                    font-style: italic;
                }
                strong {
                    font-weight: 600;
                }
                hr {
                    border: 0;
                    border-top: 1px solid #dfe2e5;
                    margin: 2em 0;
                }
            </style>
        </head>
        <body>
        {{content}}
        </body>
        </html>
        '''

        md = markdown.Markdown(extensions=['extra', 'codehilite', 'toc'])
        html_content = md.convert(content)
        full_html = html_template.replace('{{content}}', html_content)

        self.web_view.setHtml(full_html)

    def load_documents(self, category_id):
        pass

    def toggle_favorite(self):
        if not self.current_document_id:
            return

        doc = self.document_service.toggle_favorite(self.current_document_id)
        if doc:
            if doc.is_favorite:
                self.favorite_action.setIcon(QIcon.fromTheme('starred'))
                self.favorite_action.setText('取消收藏')
            else:
                self.favorite_action.setIcon(QIcon.fromTheme('non-starred'))
                self.favorite_action.setText('收藏')

    def zoom_in(self):
        current_zoom = self.web_view.zoomFactor()
        self.web_view.setZoomFactor(min(current_zoom + 0.1, 2.0))

    def zoom_out(self):
        current_zoom = self.web_view.zoomFactor()
        self.web_view.setZoomFactor(max(current_zoom - 0.1, 0.5))

    def on_tab_changed(self, index):
        if index == 1:
            self.edit_save_action.setVisible(True)
        else:
            self.edit_save_action.setVisible(False)
            if self.current_document_id:
                content = self.text_edit.toPlainText()
                self.render_markdown(content)

    def save_edits(self):
        if not self.current_document_id:
            return

        content = self.text_edit.toPlainText()
        doc = self.document_service.update_document(self.current_document_id, content=content)

        if doc:
            self.render_markdown(content)
            self.content_tabs.setCurrentIndex(0)
            QMessageBox.information(self, '提示', '保存成功')
            self.document_updated.emit(self.current_document_id)
        else:
            QMessageBox.warning(self, '警告', '保存失败')

    def on_import_clicked(self):
        self.import_requested.emit()
