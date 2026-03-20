from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTreeView,
                               QPushButton, QLineEdit, QMenu, QTreeWidget, QTreeWidgetItem,
                               QSplitter, QFrame, QLabel, QMessageBox, QInputDialog)
from PySide6.QtCore import Qt, Signal, QMimeData, QSize
from PySide6.QtGui import QIcon, QDrag, QCursor
from app.services import CategoryService, DocumentService

class LeftPanel(QWidget):
    document_selected = Signal(int)
    import_requested = Signal()
    document_import_requested = Signal()

    def __init__(self):
        super().__init__()
        self.category_service = CategoryService()
        self.document_service = DocumentService()
        self.current_category_id = None
        self.init_ui()
        self.load_file_tree()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索文档...')
        self.search_input.textChanged.connect(self.on_search)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        nav_layout = QHBoxLayout()
        self.favorites_btn = QPushButton('⭐ 收藏夹')
        self.recent_btn = QPushButton('📖 最近阅读')
        self.all_btn = QPushButton('📚 全部文档')
        self.favorites_btn.clicked.connect(self.show_favorites)
        self.recent_btn.clicked.connect(self.show_recent)
        self.all_btn.clicked.connect(self.show_all_documents)
        nav_layout.addWidget(self.favorites_btn)
        nav_layout.addWidget(self.recent_btn)
        nav_layout.addWidget(self.all_btn)
        layout.addLayout(nav_layout)

        tree_header = QHBoxLayout()
        tree_label = QLabel('知识库文件树')
        tree_label.setStyleSheet('font-weight: bold; font-size: 14px;')
        add_btn = QPushButton('+')
        add_btn.setMaximumWidth(30)
        add_btn.setToolTip('添加分类')
        add_btn.clicked.connect(self.add_root_category)
        import_btn = QPushButton('📥')
        import_btn.setMaximumWidth(30)
        import_btn.setToolTip('导入文档')
        import_btn.clicked.connect(lambda: self.import_requested.emit())
        tree_header.addWidget(tree_label)
        tree_header.addStretch()
        tree_header.addWidget(import_btn)
        tree_header.addWidget(add_btn)
        layout.addLayout(tree_header)

        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderHidden(True)
        self.file_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.file_tree.customContextMenuRequested.connect(self.show_context_menu)
        self.file_tree.itemClicked.connect(self.on_item_clicked)
        self.file_tree.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.file_tree.setDragEnabled(True)
        self.file_tree.setAcceptDrops(True)
        self.file_tree.setDropIndicatorShown(True)
        self.file_tree.setStyleSheet('''
            QTreeWidget::item {
                padding: 4px 2px;
            }
            QTreeWidget::item:hover {
                background-color: #f5f5f5;
            }
            QTreeWidget::item:selected {
                background-color: #e3f2fd;
                color: #1565c0;
            }
        ''')
        layout.addWidget(self.file_tree)

        self.load_empty_state()

    def load_empty_state(self):
        self.file_tree.clear()
        empty_item = QTreeWidgetItem(self.file_tree)
        empty_item.setText(0, '📂 暂无内容，点击导入开始使用')
        empty_item.setData(0, Qt.UserRole + 1, 'empty')
        empty_item.setForeground(0, Qt.gray)

    def load_file_tree(self):
        self.file_tree.clear()
        categories = self.category_service.get_root_categories()
        
        if not categories:
            self.load_empty_state()
            return

        for cat in categories:
            item = self._create_category_item(cat)
            self.file_tree.addTopLevelItem(item)
            item.setExpanded(True)

    def _create_category_item(self, category, parent=None):
        item = QTreeWidgetItem(parent)
        item.setText(0, f'📁 {category["name"]}')
        item.setData(0, Qt.UserRole, category['id'])
        item.setData(0, Qt.UserRole + 1, 'category')
        item.setData(0, Qt.UserRole + 2, category)

        children = self.category_service.category_dao.get_children(category['id'])
        for child in children:
            child_item = self._create_category_item(child.to_dict(), item)
            item.addChild(child_item)

        docs = self.document_service.get_documents_by_category(category['id'])
        for doc in docs['documents']:
            doc_item = self._create_document_item(doc, item)
            item.addChild(doc_item)

        return item

    def _create_document_item(self, doc, parent=None):
        item = QTreeWidgetItem(parent)
        icon = '📄'
        if doc.get('file_type') == 'markdown':
            icon = '📝'
        elif doc.get('file_type') == 'pdf':
            icon = '📕'
        
        title = doc['title']
        if doc.get('is_favorite'):
            title = f'⭐ {title}'
        
        item.setText(0, f'{icon} {title}')
        item.setData(0, Qt.UserRole, doc['id'])
        item.setData(0, Qt.UserRole + 1, 'document')
        item.setData(0, Qt.UserRole + 2, doc)
        return item

    def on_item_clicked(self, item, column):
        item_type = item.data(0, Qt.UserRole + 1)
        if item_type == 'document':
            document_id = item.data(0, Qt.UserRole)
            self.document_selected.emit(document_id)
        elif item_type == 'category':
            self.current_category_id = item.data(0, Qt.UserRole)
        elif item_type == 'empty':
            self.import_requested.emit()

    def on_item_double_clicked(self, item, column):
        item_type = item.data(0, Qt.UserRole + 1)
        if item_type == 'category':
            item.setExpanded(not item.isExpanded())

    def on_search(self, text):
        if not text:
            self.load_file_tree()
            return
        
        result = self.document_service.search_documents(text)
        self.file_tree.clear()
        
        search_header = QTreeWidgetItem(self.file_tree)
        search_header.setText(0, f'🔍 搜索结果: {len(result["documents"])}')
        search_header.setForeground(0, Qt.blue)
        search_header.setData(0, Qt.UserRole + 1, 'header')
        
        for doc in result['documents']:
            doc_item = self._create_document_item(doc, search_header)
            self.file_tree.addTopLevelItem(doc_item)
        
        search_header.setExpanded(True)

    def show_favorites(self):
        result = self.document_service.get_favorites()
        self.file_tree.clear()
        
        header = QTreeWidgetItem(self.file_tree)
        header.setText(0, f'⭐ 收藏夹 ({len(result["documents"])})')
        header.setForeground(0, Qt.blue)
        header.setData(0, Qt.UserRole + 1, 'header')
        
        for doc in result['documents']:
            doc_item = self._create_document_item(doc, header)
            self.file_tree.addTopLevelItem(doc_item)
        
        header.setExpanded(True)

    def show_recent(self):
        docs = self.document_service.get_recent_documents()
        self.file_tree.clear()
        
        header = QTreeWidgetItem(self.file_tree)
        header.setText(0, f'📖 最近阅读 ({len(docs)})')
        header.setForeground(0, Qt.blue)
        header.setData(0, Qt.UserRole + 1, 'header')
        
        for doc in docs:
            doc_item = self._create_document_item(doc, header)
            self.file_tree.addTopLevelItem(doc_item)
        
        header.setExpanded(True)

    def show_all_documents(self):
        result = self.document_service.get_all_documents()
        self.file_tree.clear()
        
        header = QTreeWidgetItem(self.file_tree)
        header.setText(0, f'📚 全部文档 ({result["total"]})')
        header.setForeground(0, Qt.blue)
        header.setData(0, Qt.UserRole + 1, 'header')
        
        for doc in result['documents']:
            doc_item = self._create_document_item(doc, header)
            self.file_tree.addTopLevelItem(doc_item)
        
        header.setExpanded(True)

    def add_root_category(self):
        text, ok = QInputDialog.getText(self, '添加分类', '分类名称:')
        if ok and text:
            result = self.category_service.create_category(text)
            if result['success']:
                self.load_file_tree()
                QMessageBox.information(self, '成功', '分类创建成功！')
            else:
                QMessageBox.warning(self, '警告', result.get('error', '创建失败'))

    def show_context_menu(self, pos):
        item = self.file_tree.itemAt(pos)
        if not item:
            self.show_empty_context_menu(pos)
            return

        item_type = item.data(0, Qt.UserRole + 1)
        if item_type == 'category':
            self.show_category_context_menu(item, pos)
        elif item_type == 'document':
            self.show_document_context_menu(item, pos)
        elif item_type == 'empty':
            self.show_empty_context_menu(pos)

    def show_empty_context_menu(self, pos):
        menu = QMenu(self)
        import_action = menu.addAction('📥 导入文档')
        add_category_action = menu.addAction('📁 新建分类')
        menu.addSeparator()
        import_folder_action = menu.addAction('📂 导入文件夹')
        
        action = menu.exec_(self.file_tree.mapToGlobal(pos))
        if action == import_action:
            self.import_requested.emit()
        elif action == import_folder_action:
            self.document_import_requested.emit()
        elif action == add_category_action:
            self.add_root_category()

    def show_category_context_menu(self, item, pos):
        menu = QMenu(self)
        import_action = menu.addAction('📥 导入文档到此分类')
        add_subcategory_action = menu.addAction('📁 新建子分类')
        menu.addSeparator()
        rename_action = menu.addAction('✏️ 重命名')
        delete_action = menu.addAction('🗑️ 删除分类')
        
        action = menu.exec_(self.file_tree.mapToGlobal(pos))
        if action == import_action:
            category_id = item.data(0, Qt.UserRole)
            self.import_requested.emit()
        elif action == add_subcategory_action:
            self.add_subcategory(item)
        elif action == rename_action:
            self.rename_category(item)
        elif action == delete_action:
            self.delete_category(item)

    def show_document_context_menu(self, item, pos):
        menu = QMenu(self)
        open_action = menu.addAction('📖 打开文档')
        menu.addSeparator()
        favorite_action = menu.addAction('⭐ 切换收藏')
        move_action = menu.addAction('📂 移动到分类')
        menu.addSeparator()
        delete_action = menu.addAction('🗑️ 删除文档')
        
        action = menu.exec_(self.file_tree.mapToGlobal(pos))
        if action == open_action:
            document_id = item.data(0, Qt.UserRole)
            self.document_selected.emit(document_id)
        elif action == favorite_action:
            self.toggle_favorite(item)
        elif action == move_action:
            self.move_document(item)
        elif action == delete_action:
            self.delete_document(item)

    def add_subcategory(self, item):
        parent_id = item.data(0, Qt.UserRole)
        text, ok = QInputDialog.getText(self, '添加子分类', '分类名称:')
        if ok and text:
            result = self.category_service.create_category(text, parent_id)
            if result['success']:
                self.load_file_tree()
                QMessageBox.information(self, '成功', '子分类创建成功！')
            else:
                QMessageBox.warning(self, '警告', result.get('error', '创建失败'))

    def rename_category(self, item):
        category_id = item.data(0, Qt.UserRole)
        old_name = item.text(0).replace('📁 ', '')
        text, ok = QInputDialog.getText(self, '重命名分类', '新名称:', text=old_name)
        if ok and text:
            result = self.category_service.update_category(category_id, text)
            if result['success']:
                self.load_file_tree()
                QMessageBox.information(self, '成功', '分类重命名成功！')
            else:
                QMessageBox.warning(self, '警告', result.get('error', '重命名失败'))

    def delete_category(self, item):
        category_id = item.data(0, Qt.UserRole)
        category_name = item.text(0).replace('📁 ', '')
        
        reply = QMessageBox.question(
            self, '确认删除', 
            f'确定要删除分类 "{category_name}" 吗？\n注意：分类下的文档不会被删除，只会移动到未分类。',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            result = self.category_service.delete_category(category_id)
            if result['success']:
                self.load_file_tree()
                QMessageBox.information(self, '成功', '分类已删除！')
            else:
                QMessageBox.warning(self, '警告', result.get('error', '删除失败'))

    def toggle_favorite(self, item):
        document_id = item.data(0, Qt.UserRole)
        doc = self.document_service.toggle_favorite(document_id)
        self.load_file_tree()
        status = '已收藏' if doc.is_favorite else '已取消收藏'
        QMessageBox.information(self, '提示', status)

    def move_document(self, item):
        document_id = item.data(0, Qt.UserRole)
        
        categories = self.category_service.get_all_categories()
        cat_list = ['[未分类]'] + [cat['name'] for cat in categories]
        
        category, ok = QInputDialog.getItem(
            self, '移动文档', '选择目标分类:',
            cat_list, 0, False
        )
        
        if ok and category:
            new_category_id = None if category == '[未分类]' else next(
                (cat['id'] for cat in categories if cat['name'] == category),
                None
            )
            result = self.document_service.update_document_category(document_id, new_category_id)
            if result['success']:
                self.load_file_tree()
                QMessageBox.information(self, '成功', '文档已移动！')
            else:
                QMessageBox.warning(self, '警告', result.get('error', '移动失败'))

    def delete_document(self, item):
        document_id = item.data(0, Qt.UserRole)
        doc_data = item.data(0, Qt.UserRole + 2)
        doc_title = doc_data.get('title', '未知文档') if doc_data else '文档'
        
        reply = QMessageBox.question(
            self, '确认删除',
            f'确定要删除文档 "{doc_title}" 吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            result = self.document_service.delete_document(document_id)
            if result['success']:
                self.load_file_tree()
                QMessageBox.information(self, '成功', '文档已删除！')
            else:
                QMessageBox.warning(self, '警告', result.get('error', '删除失败'))

    def refresh(self):
        self.load_file_tree()