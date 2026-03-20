import sys
from typing import Optional, List
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QSplitter, QFileDialog, 
    QMenuBar, QMenu, QToolBar, QMessageBox, QLabel, QStatusBar,
    QDialog, QVBoxLayout, QPushButton
)
from PySide6.QtCore import Qt, QTimer, QSettings
from PySide6.QtGui import QAction, QKeySequence, QCloseEvent

from config import config
from models import Document, Tag
from core import Database, DocumentManager, DocumentImporter
from ui.sidebar import Sidebar
from ui.reader import Reader
from ui.info_panel import InfoPanel
from ui.search_dialog import SearchDialog
from ui.widgets import show_error, show_info, show_question
from ui.styles import Colors


class WelcomeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("欢迎使用知识库")
        self.setMinimumSize(450, 350)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        title = QLabel("📚 知识库")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {Colors.TEXT_PRIMARY};")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("一个本地资料整理、检索和阅读工作台")
        subtitle.setStyleSheet(f"font-size: 12px; color: {Colors.TEXT_SECONDARY};")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        features = QLabel(
            "✅ 支持 Markdown、TXT、PDF 文档导入\n"
            "✅ 全文搜索与标签管理\n"
            "✅ 分类整理与收藏功能\n"
            "✅ 本地存储，数据安全"
        )
        features.setStyleSheet(f"font-size: 11px; color: {Colors.TEXT_PRIMARY}; line-height: 1.8;")
        layout.addWidget(features)
        
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        import_btn = QPushButton("导入文档")
        import_btn.setObjectName("PrimaryButton")
        import_btn.setMinimumWidth(120)
        import_btn.clicked.connect(self.accept)
        btn_layout.addWidget(import_btn)
        
        btn_layout.addSpacing(12)
        
        new_btn = QPushButton("新建文档")
        new_btn.setObjectName("SecondaryButton")
        new_btn.setMinimumWidth(120)
        new_btn.clicked.connect(self.reject)
        btn_layout.addWidget(new_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
    
    def get_action(self):
        return "import" if self.result() == QDialog.Accepted else "new"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.db = Database()
        self.doc_manager = DocumentManager()
        self.importer = DocumentImporter()
        
        self._current_document: Optional[Document] = None
        self._save_timer = QTimer()
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._save_current_document)
        
        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()
        self._restore_geometry()
        self._check_first_run()
    
    def _setup_ui(self):
        self.setWindowTitle(config.APP_NAME)
        self.setMinimumSize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background-color: {Colors.BORDER};
            }}
        """)
        
        self.sidebar = Sidebar()
        self.sidebar.setMinimumWidth(config.SIDEBAR_MIN_WIDTH)
        self.sidebar.document_selected.connect(self._on_document_selected)
        self.sidebar.import_requested.connect(self._import_files)
        self.sidebar.search_requested.connect(self._show_search)
        
        self.reader = Reader()
        self.reader.document_changed.connect(self._import_files)
        
        self.info_panel = InfoPanel()
        self.info_panel.setMinimumWidth(config.INFO_PANEL_MIN_WIDTH)
        self.info_panel.notes_changed.connect(self._on_notes_changed)
        self.info_panel.summary_changed.connect(self._on_summary_changed)
        self.info_panel.tag_added.connect(self._on_tag_added)
        self.info_panel.tag_removed.connect(self._on_tag_removed)
        self.info_panel.favorite_toggled.connect(self._on_favorite_toggled)
        
        splitter.addWidget(self.sidebar)
        splitter.addWidget(self.reader)
        splitter.addWidget(self.info_panel)
        
        splitter.setSizes([
            config.SIDEBAR_DEFAULT_WIDTH,
            config.WINDOW_DEFAULT_WIDTH - config.SIDEBAR_DEFAULT_WIDTH - config.INFO_PANEL_DEFAULT_WIDTH,
            config.INFO_PANEL_DEFAULT_WIDTH
        ])
        
        layout.addWidget(splitter)
    
    def _setup_menu(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("文件(&F)")
        
        import_action = QAction("导入文件...", self)
        import_action.setShortcut(QKeySequence("Ctrl+O"))
        import_action.triggered.connect(self._import_files)
        file_menu.addAction(import_action)
        
        import_dir_action = QAction("导入文件夹...", self)
        import_dir_action.setShortcut(QKeySequence("Ctrl+Shift+O"))
        import_dir_action.triggered.connect(self._import_directory)
        file_menu.addAction(import_dir_action)
        
        file_menu.addSeparator()
        
        new_doc_action = QAction("新建文档", self)
        new_doc_action.setShortcut(QKeySequence("Ctrl+N"))
        new_doc_action.triggered.connect(self._create_new_document)
        file_menu.addAction(new_doc_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        edit_menu = menubar.addMenu("编辑(&E)")
        
        search_action = QAction("搜索...", self)
        search_action.setShortcut(QKeySequence("Ctrl+F"))
        search_action.triggered.connect(self._show_search)
        edit_menu.addAction(search_action)
        
        edit_menu.addSeparator()
        
        refresh_action = QAction("刷新", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self._refresh_all)
        edit_menu.addAction(refresh_action)
        
        view_menu = menubar.addMenu("视图(&V)")
        
        toggle_sidebar = QAction("显示侧边栏", self)
        toggle_sidebar.setCheckable(True)
        toggle_sidebar.setChecked(True)
        toggle_sidebar.setShortcut(QKeySequence("Ctrl+B"))
        toggle_sidebar.triggered.connect(lambda c: self.sidebar.setVisible(c))
        view_menu.addAction(toggle_sidebar)
        
        toggle_info = QAction("显示信息面板", self)
        toggle_info.setCheckable(True)
        toggle_info.setChecked(True)
        toggle_info.setShortcut(QKeySequence("Ctrl+I"))
        toggle_info.triggered.connect(lambda c: self.info_panel.setVisible(c))
        view_menu.addAction(toggle_info)
        
        help_menu = menubar.addMenu("帮助(&H)")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_toolbar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setStyleSheet(f"""
            QToolBar {{
                background-color: {Colors.BACKGROUND};
                border-bottom: 1px solid {Colors.BORDER};
                padding: 4px 8px;
            }}
            QToolButton {{
                background-color: transparent;
                border: none;
                padding: 4px 8px;
                border-radius: 4px;
            }}
            QToolButton:hover {{
                background-color: {Colors.BACKGROUND_DARK};
            }}
        """)
        
        import_btn = toolbar.addAction("导入")
        import_btn.setToolTip("导入文件 (Ctrl+O)")
        import_btn.triggered.connect(self._import_files)
        
        new_btn = toolbar.addAction("新建")
        new_btn.setToolTip("新建文档 (Ctrl+N)")
        new_btn.triggered.connect(self._create_new_document)
        
        toolbar.addSeparator()
        
        search_btn = toolbar.addAction("搜索")
        search_btn.setToolTip("搜索 (Ctrl+F)")
        search_btn.triggered.connect(self._show_search)
        
        toolbar.addSeparator()
        
        self.doc_title_label = QLabel()
        self.doc_title_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 10pt; padding: 0 8px;")
        toolbar.addWidget(self.doc_title_label)
        
        self.addToolBar(toolbar)
    
    def _setup_statusbar(self):
        statusbar = QStatusBar()
        self.setStatusBar(statusbar)
        
        self.status_label = QLabel("就绪")
        statusbar.addWidget(self.status_label)
        
        self.doc_count_label = QLabel()
        self._update_doc_count()
        statusbar.addPermanentWidget(self.doc_count_label)
    
    def _update_doc_count(self):
        count = self.db.get_document_count()
        self.doc_count_label.setText(f"共 {count} 篇文档")
    
    def _restore_geometry(self):
        settings = QSettings(config.ORGANIZATION, config.APP_NAME)
        geometry = settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        
        state = settings.value("windowState")
        if state:
            self.restoreState(state)
    
    def _save_geometry(self):
        settings = QSettings(config.ORGANIZATION, config.APP_NAME)
        settings.setValue("geometry", self.saveGeometry())
        settings.setValue("windowState", self.saveState())
    
    def _check_first_run(self):
        settings = QSettings(config.ORGANIZATION, config.APP_NAME)
        has_shown_welcome = settings.value("has_shown_welcome", False)
        
        if self.db.get_document_count() == 0:
            if not has_shown_welcome:
                settings.setValue("has_shown_welcome", True)
                self._show_welcome_dialog()
            else:
                self.status_label.setText("点击「导入」或「新建」开始使用")
    
    def _show_welcome_dialog(self):
        dialog = WelcomeDialog(self)
        result = dialog.exec()
        
        if result == QDialog.Accepted:
            self._import_files()
        else:
            self._create_new_document()
    
    def _on_document_selected(self, doc_id: int):
        document = self.db.get_document(doc_id)
        if document:
            self._current_document = document
            self.reader.set_document(document)
            self.info_panel.set_document(document)
            self.doc_title_label.setText(document.title)
            self.status_label.setText(f"已打开: {document.title}")
    
    def _import_files(self):
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "选择要导入的文件",
            "",
            ";;".join(config.IMPORT_EXTENSIONS)
        )
        
        if file_paths:
            self._import_file_list(file_paths)
    
    def _import_directory(self):
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "选择要导入的文件夹"
        )
        
        if dir_path:
            results = self.importer.import_directory(dir_path)
            success_count = sum(1 for r in results if r.success)
            fail_count = len(results) - success_count
            
            if fail_count > 0:
                show_info(
                    f"导入完成：成功 {success_count} 个，失败 {fail_count} 个",
                    "导入结果",
                    parent=self
                )
            else:
                show_info(f"成功导入 {success_count} 个文件", "导入完成", parent=self)
            
            self.sidebar.refresh()
            self._update_doc_count()
    
    def _import_file_list(self, file_paths: List[str]):
        results = self.importer.import_files(file_paths)
        
        success_count = sum(1 for r in results if r.success)
        fail_count = len(results) - success_count
        
        if fail_count > 0:
            errors = [r.error for r in results if not r.success]
            show_info(
                f"导入完成：成功 {success_count} 个，失败 {fail_count} 个",
                "导入结果",
                details="\n".join(errors[:5]),
                parent=self
            )
        elif success_count > 0:
            self.status_label.setText(f"成功导入 {success_count} 个文件")
        
        self.sidebar.refresh()
        self._update_doc_count()
        
        if success_count == 1 and results[0].success:
            self._on_document_selected(results[0].document.id)
    
    def _create_new_document(self):
        from PySide6.QtWidgets import QInputDialog
        
        title, ok = QInputDialog.getText(self, "新建文档", "文档标题:")
        if ok and title.strip():
            document = self.doc_manager.create_document(title.strip())
            self.sidebar.refresh()
            self._update_doc_count()
            self._on_document_selected(document.id)
            self.status_label.setText(f"已创建: {title}")
    
    def _show_search(self):
        dialog = SearchDialog(self)
        dialog.document_selected.connect(self._on_document_selected)
        dialog.exec()
    
    def _on_notes_changed(self, notes: str):
        if self._current_document:
            self._current_document.notes = notes
            self._schedule_save()
    
    def _on_summary_changed(self, summary: str):
        if self._current_document:
            self._current_document.summary = summary
            self._schedule_save()
    
    def _on_tag_added(self, tag: Tag):
        if self._current_document and tag.id:
            self.doc_manager.add_tag_to_document(self._current_document.id, tag)
            self._current_document = self.db.get_document(self._current_document.id)
            self.info_panel.refresh_tags()
    
    def _on_tag_removed(self, tag_id: int):
        if self._current_document:
            self.doc_manager.remove_tag_from_document(self._current_document.id, tag_id)
            self._current_document = self.db.get_document(self._current_document.id)
            self.info_panel.refresh_tags()
    
    def _on_favorite_toggled(self):
        if self._current_document:
            self.doc_manager.toggle_favorite(self._current_document.id)
            self._current_document = self.db.get_document(self._current_document.id)
            self.info_panel.set_document(self._current_document)
            self.sidebar.refresh()
    
    def _schedule_save(self):
        self._save_timer.start(config.AUTO_SAVE_DELAY)
    
    def _save_current_document(self):
        if self._current_document:
            self.doc_manager.update_document(self._current_document)
            self.status_label.setText("已自动保存")
    
    def _refresh_all(self):
        self.sidebar.refresh()
        self._update_doc_count()
        
        if self._current_document:
            self._current_document = self.db.get_document(self._current_document.id)
            self.reader.set_document(self._current_document)
            self.info_panel.set_document(self._current_document)
        
        self.status_label.setText("已刷新")
    
    def _show_about(self):
        QMessageBox.about(
            self,
            f"关于 {config.APP_NAME}",
            f"<h2>{config.APP_NAME}</h2>"
            f"<p>版本 {config.APP_VERSION}</p>"
            f"<p>一个本地知识库管理工具</p>"
            f"<p>支持 Markdown、TXT、PDF 文档的导入、管理和全文检索</p>"
            f"<hr>"
            f"<p>数据存储位置: {config.data_dir}</p>"
        )
    
    def closeEvent(self, event: QCloseEvent):
        if self._save_timer.isActive():
            self._save_current_document()
        
        self._save_geometry()
        event.accept()
