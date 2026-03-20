from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QLineEdit, QPushButton, QLabel, QStackedWidget, QFrame,
    QSizePolicy, QMenuBar, QMenu, QToolBar, QFileDialog, QApplication
)
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QAction, QIcon, QKeySequence, QFont

import markdown
from pathlib import Path

from ..models.database import Database, DocumentModel, CategoryModel, TagModel, NoteModel
from ..core.document_manager import DocumentImporter, DocumentReader
from ..search.search_engine import SearchManager
from ..utils.styles import AppStyles
from ..utils.helpers import show_error, show_info, show_confirm

from .sidebar import SidebarWidget
from .document_list import DocumentListWidget
from .reader import ReaderWidget
from .info_panel import InfoPanelWidget
from .empty_state import EmptyStateWidget
from .dialogs import ImportDialog


class MainWindow(QMainWindow):
    document_changed = Signal(int)
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("知识库")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        self._init_database()
        self._init_ui()
        self._setup_styles()
        self._connect_signals()
        self._check_first_run()

    def _init_database(self):
        self.db = Database()
        self.document_model = DocumentModel(self.db)
        self.category_model = CategoryModel(self.db)
        self.tag_model = TagModel(self.db)
        self.note_model = NoteModel(self.db)
        
        self.search_manager = SearchManager(self.db)
        self.search_manager.set_models(self.document_model, self.tag_model)
        
        self.document_importer = DocumentImporter(self.document_model, self.tag_model)
        self.document_reader = DocumentReader(self.document_model)

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧面板
        self.left_panel = self._create_left_panel()
        self.main_splitter.addWidget(self.left_panel)
        
        # 中间阅读区
        self.center_panel = self._create_center_panel()
        self.main_splitter.addWidget(self.center_panel)
        
        # 右侧信息面板
        self.right_panel = self._create_right_panel()
        self.main_splitter.addWidget(self.right_panel)
        
        # 设置分割比例
        self.main_splitter.setSizes([250, 700, 280])
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setStretchFactor(2, 0)
        
        main_layout.addWidget(self.main_splitter)
        
        # 创建菜单栏
        self._create_menu_bar()
        
        # 创建工具栏
        self._create_tool_bar()

    def _create_left_panel(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("sidebar")
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(400)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 搜索框
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(12, 12, 12, 8)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索文档...")
        self.search_input.setClearButtonEnabled(True)
        search_layout.addWidget(self.search_input)
        
        layout.addWidget(search_container)
        
        # 侧边栏 (包含分类、文档树和标签)
        self.sidebar = SidebarWidget(self.category_model, self.tag_model, self.document_model)
        layout.addWidget(self.sidebar, 1)
        
        # 文档列表
        self.doc_list = DocumentListWidget()
        layout.addWidget(self.doc_list, 2)
        
        return panel

    def _create_center_panel(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("readerPanel")
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.stacked_widget = QStackedWidget()
        
        # 空状态
        self.empty_state = EmptyStateWidget()
        self.stacked_widget.addWidget(self.empty_state)
        
        # 阅读器
        self.reader = ReaderWidget()
        self.stacked_widget.addWidget(self.reader)
        
        layout.addWidget(self.stacked_widget)
        
        return panel

    def _create_right_panel(self) -> QWidget:
        panel = InfoPanelWidget(self.tag_model, self.note_model, self.document_model)
        panel.setObjectName("infoPanel")
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(400)
        return panel

    def _create_menu_bar(self):
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        import_action = QAction("导入文件...", self)
        import_action.setShortcut(QKeySequence.StandardKey.Open)
        import_action.triggered.connect(self._on_import_file)
        file_menu.addAction(import_action)
        
        import_folder_action = QAction("导入文件夹...", self)
        import_folder_action.triggered.connect(self._on_import_folder)
        file_menu.addAction(import_folder_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu("编辑")
        
        search_action = QAction("搜索", self)
        search_action.setShortcut(QKeySequence.StandardKey.Find)
        search_action.triggered.connect(self._focus_search)
        edit_menu.addAction(search_action)
        
        # 视图菜单
        view_menu = menubar.addMenu("视图")
        
        refresh_action = QAction("刷新", self)
        refresh_action.setShortcut(QKeySequence.StandardKey.Refresh)
        refresh_action.triggered.connect(self._refresh_all)
        view_menu.addAction(refresh_action)

    def _create_tool_bar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setFixedHeight(40)
        self.addToolBar(toolbar)
        
        # 导入按钮
        import_btn = QPushButton("导入")
        import_btn.setObjectName("primaryButton")
        import_btn.setFixedWidth(80)
        import_btn.clicked.connect(self._on_import_file)
        toolbar.addWidget(import_btn)
        
        toolbar.addSeparator()
        
        # 收藏按钮
        self.fav_btn = QPushButton("收藏")
        self.fav_btn.setCheckable(True)
        self.fav_btn.clicked.connect(self._toggle_favorite_view)
        toolbar.addWidget(self.fav_btn)

    def _setup_styles(self):
        self.setStyleSheet(AppStyles.get_stylesheet())

    def _connect_signals(self):
        # 侧边栏分类选择
        self.sidebar.category_selected.connect(self._on_category_selected)
        self.sidebar.tag_selected.connect(self._on_tag_selected)
        self.sidebar.document_selected.connect(self._on_document_selected)

        # 文档列表选择
        self.doc_list.document_selected.connect(self._on_document_selected)

        # 搜索
        self.search_input.returnPressed.connect(self._on_search)
        self.search_input.textChanged.connect(self._on_search_text_changed)

        # 右侧面板
        self.right_panel.tag_added.connect(self._on_tag_added_to_doc)
        self.right_panel.tag_removed.connect(self._on_tag_removed_from_doc)
        self.right_panel.note_saved.connect(self._on_note_saved)
        self.right_panel.summary_saved.connect(self._on_summary_saved)

        # 阅读器
        self.reader.favorite_toggled.connect(self._on_favorite_toggled)

        # 空状态
        self.empty_state.import_clicked.connect(self._on_import_file)
        self.empty_state.create_sample_clicked.connect(self._on_create_sample_documents)

    def _check_first_run(self):
        stats = self.document_model.get_statistics()
        if stats['total_documents'] == 0:
            self._show_welcome_state()
        else:
            self._load_all_documents()
            self._show_no_selection_state()

    def _show_welcome_state(self):
        """显示欢迎状态"""
        self.empty_state.set_welcome_mode()
        self.stacked_widget.setCurrentWidget(self.empty_state)

    def _show_no_selection_state(self):
        """显示未选择文档状态"""
        self.empty_state.set_no_selection_mode()
        self.stacked_widget.setCurrentWidget(self.empty_state)

    def _show_empty_category_state(self):
        """显示分类为空状态"""
        self.empty_state.set_empty_mode()
        self.stacked_widget.setCurrentWidget(self.empty_state)

    def _show_search_empty_state(self, query: str):
        """显示搜索无结果状态"""
        self.empty_state.set_search_empty_mode(query)
        self.stacked_widget.setCurrentWidget(self.empty_state)

    def _load_all_documents(self):
        documents = self.document_reader.get_recent_documents(limit=100)
        self.doc_list.set_documents(documents)
        self.sidebar.refresh_tags()

    def _on_create_sample_documents(self):
        """创建示例文档"""
        sample_docs = [
            {
                "title": "欢迎使用知识库",
                "content": """# 欢迎使用知识库

这是一个示例文档，帮助你快速了解知识库的功能。

## 功能介绍

### 1. 文档导入
- 支持 Markdown、TXT、PDF 格式
- 批量导入文件夹
- 自动提取标题和摘要

### 2. 分类管理
- 创建多级分类
- 拖拽整理文档
- 快速筛选浏览

### 3. 标签系统
- 为文档添加标签
- 通过标签筛选
- 快速定位相关内容

### 4. 全文搜索
- 支持标题和内容搜索
- 搜索结果高亮显示
- 快速跳转到对应位置

## 开始使用

点击左侧的「导入」按钮，开始添加你的文档吧！
""",
                "content_type": "markdown",
                "summary": "知识库功能介绍文档，包含导入、分类、标签、搜索等功能说明"
            },
            {
                "title": "Markdown 语法指南",
                "content": """# Markdown 语法指南

## 标题
使用 # 表示标题，# 数量表示级别

## 列表
- 无序列表项
- 另一个项
  - 子项

1. 有序列表
2. 第二项

## 代码
行内代码：`code`

代码块：
```python
print("Hello World")
```

## 链接和图片
[链接文本](https://example.com)

## 引用
> 这是一段引用文字

## 表格
| 列1 | 列2 |
|-----|-----|
| A   | B   |
""",
                "content_type": "markdown",
                "summary": "Markdown 基础语法快速参考指南"
            }
        ]

        count = 0
        for doc_data in sample_docs:
            doc_id = self.document_model.create(**doc_data)
            if doc_id:
                self.search_manager.index_document(doc_id)
                count += 1

        if count > 0:
            self._refresh_all()
            self._show_no_selection_state()
            from ..utils.helpers import show_info
            show_info(self, "创建成功", f"已创建 {count} 个示例文档")

    def _refresh_all(self):
        self._load_all_documents()
        self.sidebar.refresh_categories()

    def _on_category_selected(self, category_id: int):
        if category_id == -1:
            documents = self.document_reader.get_recent_documents()
        elif category_id == -2:
            # 收藏
            documents = self.document_reader.get_favorites()
        else:
            documents = self.document_reader.get_by_category(category_id)

        self.doc_list.set_documents(documents)

        # 如果分类为空，显示空状态
        if not documents:
            self._show_empty_category_state()

    def _on_tag_selected(self, tag_name: str):
        documents = self.search_manager.search_by_tag(tag_name)
        self.doc_list.set_documents(documents)

        if not documents:
            self._show_empty_category_state()

    def _on_document_selected(self, doc_id: int):
        doc = self.document_reader.get_document(doc_id)
        if doc:
            self.current_doc_id = doc_id
            self.reader.set_document(doc)
            self.right_panel.set_document(doc)
            self.stacked_widget.setCurrentWidget(self.reader)
            self.document_changed.emit(doc_id)

    def _on_search(self):
        query = self.search_input.text().strip()
        if query:
            results = self.search_manager.search(query)
            self.doc_list.set_documents(results, is_search_results=True)

            # 如果搜索无结果，显示空状态
            if not results:
                self._show_search_empty_state(query)
        else:
            self._load_all_documents()

    def _on_search_text_changed(self, text: str):
        """搜索文本变化时实时搜索"""
        if len(text) >= 2:  # 至少2个字符才开始搜索
            self._on_search()
        elif len(text) == 0:
            self._load_all_documents()

    def _focus_search(self):
        self.search_input.setFocus()
        self.search_input.selectAll()

    def _toggle_favorite_view(self, checked: bool):
        if checked:
            documents = self.document_reader.get_favorites()
            self.doc_list.set_documents(documents)
        else:
            self._load_all_documents()

    def _on_favorite_toggled(self, doc_id: int, is_favorite: bool):
        self.document_model.update(doc_id, is_favorite=1 if is_favorite else 0)
        self.right_panel.update_favorite_status(is_favorite)

    def _on_tag_added_to_doc(self, tag_name: str):
        if hasattr(self, 'current_doc_id'):
            tag_id = self.tag_model.create(tag_name)
            self.tag_model.add_to_document(self.current_doc_id, tag_id)
            self.search_manager.index_document(self.current_doc_id)
            self.right_panel.refresh_tags(self.current_doc_id)
            self.sidebar.refresh_tags()

    def _on_tag_removed_from_doc(self, tag_id: int):
        if hasattr(self, 'current_doc_id'):
            self.tag_model.remove_from_document(self.current_doc_id, tag_id)
            self.search_manager.index_document(self.current_doc_id)
            self.right_panel.refresh_tags(self.current_doc_id)

    def _on_note_saved(self, content: str):
        if hasattr(self, 'current_doc_id'):
            notes = self.note_model.get_by_document(self.current_doc_id)
            if notes:
                self.note_model.update(notes[0]['id'], content)
            else:
                self.note_model.create(self.current_doc_id, content)

    def _on_summary_saved(self, summary: str):
        """摘要保存后的处理"""
        if hasattr(self, 'current_doc_id'):
            # 更新搜索索引
            self.search_manager.update_document_index(self.current_doc_id)
            # 刷新侧边栏和列表
            self.sidebar.refresh_categories()

    def _on_import_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入文件", "",
            "文档文件 (*.md *.markdown *.txt *.pdf);;所有文件 (*.*)"
        )
        if file_path:
            self._import_single_file(file_path)

    def _on_import_folder(self):
        dir_path = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if dir_path:
            dialog = ImportDialog(self, dir_path)
            if dialog.exec():
                category_id = dialog.get_selected_category()
                recursive = dialog.is_recursive()
                self._import_directory(dir_path, category_id, recursive)

    def _import_single_file(self, file_path: str):
        result = self.document_importer.import_file(file_path)
        if result.success:
            self.search_manager.index_document(result.document_id)
            self._refresh_all()
            self._show_no_selection_state()
            show_info(self, "导入成功", f"已导入: {result.title}")
        else:
            show_error(self, "导入失败", result.error_message)

    def _import_directory(self, dir_path: str, category_id: int, recursive: bool):
        self.document_importer.set_progress_callback(
            lambda f, i, t: QApplication.processEvents()
        )
        
        results = self.document_importer.import_directory(
            dir_path, category_id, recursive
        )
        
        success_count = sum(1 for r in results if r.success)
        fail_count = len(results) - success_count
        
        for result in results:
            if result.success:
                self.search_manager.index_document(result.document_id)
        
        self._refresh_all()
        self._show_no_selection_state()

        if fail_count > 0:
            show_info(self, "导入完成",
                     f"成功: {success_count} 个文件\n失败: {fail_count} 个文件")
        else:
            show_info(self, "导入完成", f"成功导入 {success_count} 个文件")

    def closeEvent(self, event):
        event.accept()
