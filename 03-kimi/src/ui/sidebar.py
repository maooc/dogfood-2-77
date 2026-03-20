from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTreeWidget, 
    QTreeWidgetItem, QPushButton, QMenu, QLineEdit, QInputDialog
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QFont

from ..utils.styles import AppStyles


class SidebarWidget(QWidget):
    category_selected = Signal(int)
    tag_selected = Signal(str)
    document_selected = Signal(int)  # 新增：文档选择信号
    
    def __init__(self, category_model, tag_model, document_model, parent=None):
        super().__init__(parent)
        self.category_model = category_model
        self.tag_model = tag_model
        self.document_model = document_model
        self._init_ui()
        self.refresh_categories()
        self.refresh_tags()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 分类部分
        category_header = QWidget()
        category_header_layout = QHBoxLayout(category_header)
        category_header_layout.setContentsMargins(12, 8, 8, 8)
        
        category_label = QLabel("知识库")
        category_label.setObjectName("sidebarTitle")
        category_header_layout.addWidget(category_label)
        
        category_header_layout.addStretch()
        
        add_category_btn = QPushButton("+")
        add_category_btn.setObjectName("iconButton")
        add_category_btn.setFixedSize(24, 24)
        add_category_btn.clicked.connect(self._on_add_category)
        category_header_layout.addWidget(add_category_btn)
        
        layout.addWidget(category_header)
        
        # 分类树（包含文档）
        self.category_tree = QTreeWidget()
        self.category_tree.setHeaderHidden(True)
        self.category_tree.setIndentation(16)
        self.category_tree.itemClicked.connect(self._on_tree_item_clicked)
        self.category_tree.itemExpanded.connect(self._on_item_expanded)
        self.category_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.category_tree.customContextMenuRequested.connect(self._show_tree_menu)
        layout.addWidget(self.category_tree, 2)
        
        # 标签部分
        tag_header = QWidget()
        tag_header_layout = QHBoxLayout(tag_header)
        tag_header_layout.setContentsMargins(12, 8, 8, 8)
        
        tag_label = QLabel("标签")
        tag_label.setObjectName("sidebarTitle")
        tag_header_layout.addWidget(tag_label)
        
        layout.addWidget(tag_header)
        
        # 标签列表
        self.tag_list = QTreeWidget()
        self.tag_list.setHeaderHidden(True)
        self.tag_list.setIndentation(0)
        self.tag_list.itemClicked.connect(self._on_tag_clicked)
        layout.addWidget(self.tag_list, 1)

    def refresh_categories(self):
        self.category_tree.clear()
        
        # 添加"全部文档"
        all_item = QTreeWidgetItem(self.category_tree)
        all_item.setText(0, "📁 全部文档")
        all_item.setData(0, Qt.ItemDataRole.UserRole, (-1, 'category'))
        all_item.setFont(0, QFont("Segoe UI", 10, QFont.Weight.Medium))
        
        # 添加收藏
        fav_item = QTreeWidgetItem(self.category_tree)
        fav_item.setText(0, "⭐ 收藏")
        fav_item.setData(0, Qt.ItemDataRole.UserRole, (-2, 'favorites'))
        fav_item.setFont(0, QFont("Segoe UI", 10, QFont.Weight.Medium))
        
        # 添加分类树（包含文档）
        categories = self.category_model.get_tree()
        self._add_categories_to_tree(categories, self.category_tree)
        
        self.category_tree.expandToDepth(1)

    def _add_categories_to_tree(self, categories, parent):
        for cat in categories:
            if isinstance(parent, QTreeWidget):
                item = QTreeWidgetItem(parent)
            else:
                item = QTreeWidgetItem(parent)
            
            doc_count = cat.get('document_count', 0)
            item.setText(0, f"📁 {cat['name']} ({doc_count})")
            item.setData(0, Qt.ItemDataRole.UserRole, (cat['id'], 'category'))
            item.setFont(0, QFont("Segoe UI", 10, QFont.Weight.Medium))
            
            # 加载该分类下的文档
            if cat['id'] != 1:  # 不是未分类
                self._load_documents_for_category(item, cat['id'])
            
            # 递归添加子分类
            if cat.get('children'):
                self._add_categories_to_tree(cat['children'], item)

    def _load_documents_for_category(self, parent_item, category_id):
        """加载分类下的文档到树中"""
        documents = self.document_model.get_all(category_id=category_id, limit=100)
        for doc in documents:
            doc_item = QTreeWidgetItem(parent_item)
            title = doc.get('title', '无标题')
            if len(title) > 30:
                title = title[:27] + "..."
            
            # 根据内容类型显示不同图标
            content_type = doc.get('content_type', 'markdown')
            icon = "📝" if content_type == 'markdown' else "📄" if content_type == 'text' else "📕"
            
            doc_item.setText(0, f"  {icon} {title}")
            doc_item.setData(0, Qt.ItemDataRole.UserRole, (doc['id'], 'document'))
            doc_item.setToolTip(0, doc.get('title', ''))
            
            # 如果是收藏，添加标记
            if doc.get('is_favorite'):
                doc_item.setForeground(0, Qt.GlobalColor.darkYellow)

    def _on_item_expanded(self, item):
        """展开时刷新文档列表"""
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if data and data[1] == 'category':
            category_id = data[0]
            # 清除旧的文档项
            children_to_remove = []
            for i in range(item.childCount()):
                child = item.child(i)
                child_data = child.data(0, Qt.ItemDataRole.UserRole)
                if child_data and child_data[1] == 'document':
                    children_to_remove.append(child)
            
            for child in children_to_remove:
                item.removeChild(child)
            
            # 重新加载文档
            self._load_documents_for_category(item, category_id)

    def _on_tree_item_clicked(self, item):
        """处理树项点击"""
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not data:
            return
        
        item_id, item_type = data
        
        if item_type == 'category':
            self.category_selected.emit(item_id)
        elif item_type == 'document':
            self.document_selected.emit(item_id)
        elif item_type == 'favorites':
            self.category_selected.emit(-2)  # -2 表示收藏

    def refresh_tags(self):
        self.tag_list.clear()
        
        if self.tag_model:
            tags = self.tag_model.get_all()
            for tag in tags:
                item = QTreeWidgetItem(self.tag_list)
                item.setText(0, f"🏷️ {tag['name']} ({tag.get('document_count', 0)})")
                item.setData(0, Qt.ItemDataRole.UserRole, tag['name'])

    def _on_tag_clicked(self, item):
        tag_name = item.data(0, Qt.ItemDataRole.UserRole)
        self.tag_selected.emit(tag_name)

    def _on_add_category(self):
        name, ok = QInputDialog.getText(self, "新建分类", "分类名称:")
        if ok and name.strip():
            current_item = self.category_tree.currentItem()
            parent_id = None
            if current_item:
                data = current_item.data(0, Qt.ItemDataRole.UserRole)
                if data and data[1] == 'category':
                    parent_id = data[0] if data[0] > 0 else None
            
            self.category_model.create(name.strip(), parent_id)
            self.refresh_categories()

    def _show_tree_menu(self, position):
        item = self.category_tree.itemAt(position)
        if not item:
            return
        
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not data:
            return
        
        item_id, item_type = data
        
        menu = QMenu(self)
        
        if item_type == 'category':
            if item_id > 0:  # 不是"全部文档"或"收藏"
                rename_action = QAction("重命名", self)
                rename_action.triggered.connect(lambda: self._rename_category(item))
                menu.addAction(rename_action)
                
                delete_action = QAction("删除", self)
                delete_action.triggered.connect(lambda: self._delete_category(item_id))
                menu.addAction(delete_action)
                
                menu.addSeparator()
            
            refresh_action = QAction("刷新", self)
            refresh_action.triggered.connect(self.refresh_categories)
            menu.addAction(refresh_action)
            
        elif item_type == 'document':
            open_action = QAction("打开", self)
            open_action.triggered.connect(lambda: self.document_selected.emit(item_id))
            menu.addAction(open_action)
            
            menu.addSeparator()
            
            # 获取文档信息
            doc = self.document_model.get_by_id(item_id)
            if doc:
                is_fav = bool(doc.get('is_favorite', 0))
                fav_action = QAction("取消收藏" if is_fav else "收藏", self)
                fav_action.triggered.connect(lambda: self._toggle_favorite(item_id, not is_fav))
                menu.addAction(fav_action)
        
        if not menu.isEmpty():
            menu.exec(self.category_tree.viewport().mapToGlobal(position))

    def _rename_category(self, item):
        old_name = item.text(0).split(" (")[0].replace("📁 ", "")
        new_name, ok = QInputDialog.getText(
            self, "重命名分类", "新名称:", text=old_name
        )
        if ok and new_name.strip():
            data = item.data(0, Qt.ItemDataRole.UserRole)
            if data:
                category_id = data[0]
                self.category_model.update(category_id, new_name.strip())
                self.refresh_categories()

    def _delete_category(self, category_id):
        from ..utils.helpers import show_confirm
        if category_id == 1:
            from ..utils.helpers import show_error
            show_error(self, "无法删除", "默认分类不能删除")
            return
            
        if show_confirm(self, "确认删除", "确定要删除这个分类吗？\n分类下的文档将移到未分类。"):
            self.category_model.delete(category_id)
            self.refresh_categories()

    def _toggle_favorite(self, doc_id, is_favorite):
        self.document_model.update(doc_id, is_favorite=1 if is_favorite else 0)
        self.refresh_categories()
