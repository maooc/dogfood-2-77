from typing import Optional, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTreeWidget, QTreeWidgetItem, QMenu, QInputDialog, QMessageBox,
    QAbstractItemView, QFrame, QHeaderView
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QAction, QColor

from models import Document, Category, DocumentStatus
from core import Database, DocumentManager
from ui.styles import Colors
from config import config


class Sidebar(QWidget):
    document_selected = Signal(int)
    category_selected = Signal(object)
    import_requested = Signal()
    search_requested = Signal()
    
    CATEGORY_ALL = "all"
    CATEGORY_FAVORITES = "favorites"
    CATEGORY_UNCATEGORIZED = "uncategorized"
    
    TYPE_CATEGORY = 1
    TYPE_DOCUMENT = 2
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = Database()
        self.doc_manager = DocumentManager()
        self._current_category = self.CATEGORY_ALL
        self._current_category_id: Optional[int] = None
        self._setup_ui()
        self._load_tree()
    
    def _setup_ui(self):
        self.setObjectName("Sidebar")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 12, 12, 8)
        
        title = QLabel("知识库")
        title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {Colors.TEXT_PRIMARY};")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        search_btn = QPushButton("🔍")
        search_btn.setObjectName("IconButton")
        search_btn.setFixedSize(28, 28)
        search_btn.setToolTip("搜索 (Ctrl+F)")
        search_btn.clicked.connect(self.search_requested.emit)
        header_layout.addWidget(search_btn)
        
        import_btn = QPushButton("+")
        import_btn.setObjectName("IconButton")
        import_btn.setFixedSize(28, 28)
        import_btn.setToolTip("导入文档 (Ctrl+O)")
        import_btn.clicked.connect(self.import_requested.emit)
        header_layout.addWidget(import_btn)
        
        layout.addWidget(header)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"background-color: {Colors.BORDER}; max-height: 1px;")
        layout.addWidget(line)
        
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setFrameShape(QFrame.NoFrame)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._show_context_menu)
        self.tree.itemClicked.connect(self._on_item_clicked)
        self.tree.itemExpanded.connect(self._on_item_expanded)
        self.tree.itemCollapsed.connect(self._on_item_collapsed)
        self.tree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree.setAnimated(True)
        self.tree.setExpandsOnDoubleClick(False)
        layout.addWidget(self.tree, 1)
        
        bottom_bar = QWidget()
        bottom_layout = QHBoxLayout(bottom_bar)
        bottom_layout.setContentsMargins(12, 8, 12, 8)
        
        add_cat_btn = QPushButton("+ 新建分类")
        add_cat_btn.setObjectName("SecondaryButton")
        add_cat_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TEXT_SECONDARY};
                border: none;
                text-align: left;
                padding: 4px 8px;
            }}
            QPushButton:hover {{
                color: {Colors.ACCENT};
            }}
        """)
        add_cat_btn.clicked.connect(self._add_category)
        bottom_layout.addWidget(add_cat_btn)
        bottom_layout.addStretch()
        
        layout.addWidget(bottom_bar)
    
    def _load_tree(self):
        self.tree.clear()
        
        all_item = QTreeWidgetItem(self.tree)
        all_item.setText(0, "📚 全部文档")
        all_item.setData(0, Qt.UserRole, self.CATEGORY_ALL)
        all_item.setData(0, Qt.UserRole + 1, self.TYPE_CATEGORY)
        all_item.setExpanded(True)
        self._load_documents_under_item(all_item, None)
        
        favorites_item = QTreeWidgetItem(self.tree)
        favorites_item.setText(0, "⭐ 收藏")
        favorites_item.setData(0, Qt.UserRole, self.CATEGORY_FAVORITES)
        favorites_item.setData(0, Qt.UserRole + 1, self.TYPE_CATEGORY)
        self._load_documents_under_item(favorites_item, None, status=DocumentStatus.FAVORITE)
        
        uncategorized_item = QTreeWidgetItem(self.tree)
        uncategorized_item.setText(0, "📁 未分类")
        uncategorized_item.setData(0, Qt.UserRole, self.CATEGORY_UNCATEGORIZED)
        uncategorized_item.setData(0, Qt.UserRole + 1, self.TYPE_CATEGORY)
        self._load_uncategorized_documents(uncategorized_item)
        
        categories = self.db.get_category_tree()
        for category in categories:
            self._add_category_item(self.tree, category)
    
    def _add_category_item(self, parent, category: Category):
        item = QTreeWidgetItem(parent)
        doc_count = self.db.get_document_count(category.id)
        item.setText(0, f"📂 {category.name} ({doc_count})")
        item.setData(0, Qt.UserRole, category.id)
        item.setData(0, Qt.UserRole + 1, self.TYPE_CATEGORY)
        item.setToolTip(0, category.description or category.name)
        
        self._load_documents_under_item(item, category.id)
        
        for child in category.children:
            self._add_category_item(item, child)
        
        item.setExpanded(False)
    
    def _load_documents_under_item(self, parent_item: QTreeWidgetItem, category_id: Optional[int], 
                                    status: Optional[DocumentStatus] = None):
        if status:
            documents = self.db.get_all_documents(status=status)
        elif category_id is not None:
            documents = self.db.get_all_documents(category_id=category_id)
        else:
            documents = self.db.get_all_documents()
        
        for doc in documents:
            self._add_document_item(parent_item, doc)
    
    def _load_uncategorized_documents(self, parent_item: QTreeWidgetItem):
        all_docs = self.db.get_all_documents()
        documents = [d for d in all_docs if d.category_id is None]
        
        for doc in documents:
            self._add_document_item(parent_item, doc)
    
    def _add_document_item(self, parent_item: QTreeWidgetItem, doc: Document):
        item = QTreeWidgetItem(parent_item)
        
        type_icons = {
            'md': '📝',
            'txt': '📄',
            'pdf': '📕'
        }
        type_icon = type_icons.get(doc.file_type, '📄')
        
        if doc.is_favorite:
            icon = f"⭐{type_icon}"
        else:
            icon = type_icon
        
        item.setText(0, f"{icon} {doc.title}")
        item.setData(0, Qt.UserRole, doc.id)
        item.setData(0, Qt.UserRole + 1, self.TYPE_DOCUMENT)
        
        tooltip = f"{doc.title}\n类型: {doc.file_type.upper()}\n"
        if doc.summary:
            tooltip += f"摘要: {doc.summary[:50]}...\n"
        tooltip += f"更新: {doc.updated_at.strftime('%Y-%m-%d %H:%M')}"
        item.setToolTip(0, tooltip)
    
    def _on_item_clicked(self, item: QTreeWidgetItem):
        item_type = item.data(0, Qt.UserRole + 1)
        item_id = item.data(0, Qt.UserRole)
        
        if item_type == self.TYPE_DOCUMENT:
            if item_id:
                self.document_selected.emit(item_id)
        elif item_type == self.TYPE_CATEGORY:
            self._current_category = item_id
            self._current_category_id = None if item_id in [self.CATEGORY_ALL, self.CATEGORY_FAVORITES, self.CATEGORY_UNCATEGORIZED] else item_id
            
            if item_id == self.CATEGORY_ALL:
                self.category_selected.emit(None)
            elif item_id == self.CATEGORY_FAVORITES:
                self.category_selected.emit("favorites")
            elif item_id == self.CATEGORY_UNCATEGORIZED:
                self.category_selected.emit("uncategorized")
            else:
                self.category_selected.emit(item_id)
    
    def _on_item_expanded(self, item: QTreeWidgetItem):
        item_type = item.data(0, Qt.UserRole + 1)
        if item_type == self.TYPE_CATEGORY:
            text = item.text(0)
            if text.startswith("📂"):
                item.setText(0, text.replace("📂", "📂"))
    
    def _on_item_collapsed(self, item: QTreeWidgetItem):
        pass
    
    def _show_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item:
            self._show_empty_context_menu(pos)
            return
        
        item_type = item.data(0, Qt.UserRole + 1)
        
        if item_type == self.TYPE_DOCUMENT:
            self._show_document_context_menu(pos, item)
        elif item_type == self.TYPE_CATEGORY:
            self._show_category_context_menu(pos, item)
    
    def _show_empty_context_menu(self, pos):
        menu = QMenu(self)
        
        add_cat = QAction("新建分类", self)
        add_cat.triggered.connect(self._add_category)
        menu.addAction(add_cat)
        
        menu.exec(self.tree.mapToGlobal(pos))
    
    def _show_document_context_menu(self, pos, item: QTreeWidgetItem):
        doc_id = item.data(0, Qt.UserRole)
        document = self.db.get_document(doc_id)
        if not document:
            return
        
        menu = QMenu(self)
        
        if document.is_favorite:
            fav_action = QAction("★ 取消收藏", self)
            fav_action.triggered.connect(lambda: self._toggle_favorite(doc_id, False))
        else:
            fav_action = QAction("☆ 收藏", self)
            fav_action.triggered.connect(lambda: self._toggle_favorite(doc_id, True))
        menu.addAction(fav_action)
        
        move_menu = menu.addMenu("移动到分类")
        
        no_cat = QAction("(未分类)", self)
        no_cat.triggered.connect(lambda: self._move_to_category(doc_id, None))
        move_menu.addAction(no_cat)
        
        move_menu.addSeparator()
        
        categories = self.db.get_all_categories()
        for cat in categories:
            cat_action = QAction(cat.name, self)
            cat_action.triggered.connect(lambda checked, c=cat.id: self._move_to_category(doc_id, c))
            move_menu.addAction(cat_action)
        
        menu.addSeparator()
        
        reimport_action = QAction("重新导入", self)
        reimport_action.triggered.connect(lambda: self._reimport_document(doc_id))
        menu.addAction(reimport_action)
        
        menu.addSeparator()
        
        delete_action = QAction("删除", self)
        delete_action.triggered.connect(lambda: self._delete_document(doc_id))
        menu.addAction(delete_action)
        
        menu.exec(self.tree.mapToGlobal(pos))
    
    def _show_category_context_menu(self, pos, item: QTreeWidgetItem):
        category_id = item.data(0, Qt.UserRole)
        
        if category_id in [self.CATEGORY_ALL, self.CATEGORY_FAVORITES, self.CATEGORY_UNCATEGORIZED]:
            return
        
        menu = QMenu(self)
        
        add_sub = QAction("添加子分类", self)
        add_sub.triggered.connect(lambda: self._add_sub_category(category_id))
        menu.addAction(add_sub)
        
        rename_action = QAction("重命名", self)
        rename_action.triggered.connect(lambda: self._rename_category(category_id))
        menu.addAction(rename_action)
        
        menu.addSeparator()
        
        delete_action = QAction("删除分类", self)
        delete_action.triggered.connect(lambda: self._delete_category(category_id))
        menu.addAction(delete_action)
        
        menu.exec(self.tree.mapToGlobal(pos))
    
    def _add_category(self, parent_id: Optional[int] = None):
        name, ok = QInputDialog.getText(self, "新建分类", "分类名称:")
        if ok and name.strip():
            category = Category(name=name.strip(), parent_id=parent_id)
            self.db.add_category(category)
            self._load_tree()
    
    def _add_sub_category(self, parent_id: int):
        self._add_category(parent_id)
    
    def _rename_category(self, category_id: int):
        category = self.db.get_category(category_id)
        if category:
            name, ok = QInputDialog.getText(self, "重命名分类", "分类名称:", text=category.name)
            if ok and name.strip():
                category.name = name.strip()
                self.db.update_category(category)
                self._load_tree()
    
    def _delete_category(self, category_id: int):
        reply = QMessageBox.question(
            self, "确认删除", 
            "删除此分类后，分类下的文档将变为未分类状态。\n确定要删除吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.db.delete_category(category_id)
            self._load_tree()
    
    def _toggle_favorite(self, doc_id: int, favorite: bool):
        document = self.db.get_document(doc_id)
        if document:
            document.status = DocumentStatus.FAVORITE if favorite else DocumentStatus.NORMAL
            self.db.update_document(document)
            self._load_tree()
    
    def _move_to_category(self, doc_id: int, category_id: Optional[int]):
        document = self.db.get_document(doc_id)
        if document:
            document.category_id = category_id
            self.db.update_document(document)
            self._load_tree()
    
    def _reimport_document(self, doc_id: int):
        from core import DocumentImporter
        importer = DocumentImporter()
        result = importer.reimport_document(doc_id)
        if result.success:
            self._load_tree()
            QMessageBox.information(self, "重新导入", "文档已成功重新导入")
        else:
            QMessageBox.warning(self, "重新导入失败", result.error or "未知错误")
    
    def _delete_document(self, doc_id: int):
        reply = QMessageBox.question(
            self, "确认删除", 
            "确定要删除此文档吗？\n此操作不可恢复。",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.doc_manager.delete_document(doc_id)
            self._load_tree()
    
    def refresh(self):
        self._load_tree()
    
    def refresh_documents(self):
        self._load_tree()
    
    def refresh_categories(self):
        self._load_tree()
    
    def get_selected_document_id(self) -> Optional[int]:
        items = self.tree.selectedItems()
        if items:
            item = items[0]
            if item.data(0, Qt.UserRole + 1) == self.TYPE_DOCUMENT:
                return item.data(0, Qt.UserRole)
        return None
    
    def get_document_count(self) -> int:
        return self.db.get_document_count()
