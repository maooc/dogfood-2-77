from PySide6.QtWidgets import (QMainWindow, QSplitter, QWidget, QVBoxLayout, QHBoxLayout,
                               QStatusBar, QMenuBar, QMenu, QApplication, QMessageBox, QProgressDialog,
                               QFileDialog, QDialog, QLabel, QPushButton, QButtonGroup, QRadioButton)
from PySide6.QtCore import Qt, QSettings, QSize, QThread, Signal
from PySide6.QtGui import QAction, QIcon, QKeySequence
from pathlib import Path
from config import UI_CONFIG, STYLE
from app.services import DocumentService, CategoryService
from .left_panel import LeftPanel
from .center_panel import CenterPanel
from .right_panel import RightPanel
class ImportWorker(QThread):
    progress_updated = Signal(int, str)
    finished = Signal(dict)

    def __init__(self, files, category_id):
        super().__init__()
        self.files = files
        self.category_id = category_id
        self.document_service = DocumentService()

    def run(self):
        total = len(self.files)
        results = {'success': [], 'failed': [], 'skipped': []}

        for i, file_path in enumerate(self.files, 1):
            self.progress_updated.emit(i, f'正在导入: {Path(file_path).name}')
            result = self.document_service.import_document(file_path, self.category_id)
            if result['success']:
                results['success'].append(result)
            elif '已导入过' in result.get('error', ''):
                results['skipped'].append(result)
            else:
                results['failed'].append(result)

        self.finished.emit(results)


class WelcomeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('欢迎使用本地知识库')
        self.setFixedSize(500, 400)
        self.choice = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel('📚 本地知识库')
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet('font-size: 28px; font-weight: bold; color: #1976d2;')
        layout.addWidget(title)

        desc = QLabel('这是一个用于整理、检索和阅读资料的工作台。\n您可以开始导入资料或创建分类来组织您的内容。')
        desc.setAlignment(Qt.AlignCenter)
        desc.setWordWrap(True)
        desc.setStyleSheet('font-size: 14px; color: #666; line-height: 1.8;')
        layout.addWidget(desc)

        self.button_group = QButtonGroup()
        self.import_radio = QRadioButton('导入本地文件')
        self.import_radio.setChecked(True)
        self.create_radio = QRadioButton('创建分类结构')
        self.later_radio = QRadioButton('稍后再说')
        self.button_group.addButton(self.import_radio, 0)
        self.button_group.addButton(self.create_radio, 1)
        self.button_group.addButton(self.later_radio, 2)

        radio_layout = QVBoxLayout()
        radio_layout.setSpacing(12)
        radio_layout.addWidget(self.import_radio)
        radio_layout.addWidget(self.create_radio)
        radio_layout.addWidget(self.later_radio)
        layout.addLayout(radio_layout)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        cancel_btn = QPushButton('取消')
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton('开始')
        ok_btn.clicked.connect(self.accept)
        ok_btn.setStyleSheet('background-color: #1976d2; color: white;')
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

    def get_choice(self):
        return self.button_group.checkedId()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_document = None
        self.settings = QSettings('KnowledgeBase', 'KnowledgeBaseApp')
        self.document_service = DocumentService()
        self.category_service = CategoryService()
        self.import_worker = None
        self.init_ui()
        self.load_settings()
        self.check_first_run()
    def init_ui(self):
        self.setWindowTitle(UI_CONFIG['window_title'])
        self.resize(*UI_CONFIG['window_size'])
        self.setMinimumSize(*UI_CONFIG['min_window_size'])
        self.setStyleSheet(STYLE)
        self.create_menu_bar()
        self.create_tool_bar()
        self.create_status_bar()
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        self.splitter = QSplitter(Qt.Horizontal)
        self.left_panel = LeftPanel()
        self.center_panel = CenterPanel()
        self.right_panel = RightPanel()
        self.splitter.addWidget(self.left_panel)
        self.splitter.addWidget(self.center_panel)
        self.splitter.addWidget(self.right_panel)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 3)
        self.splitter.setStretchFactor(2, 1)
        self.splitter.setSizes([
            UI_CONFIG['sidebar_width'],
            600,
            UI_CONFIG['info_panel_width']
        ])
        main_layout.addWidget(self.splitter)
        self.connect_signals()
    def create_menu_bar(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu('文件(&F)')

        import_action = QAction('导入文件(&I)...', self)
        import_action.triggered.connect(self.import_files)

        import_folder_action = QAction('导入文件夹(&L)...', self)
        import_folder_action.triggered.connect(self.import_folder)

        rebuild_index_action = QAction('重建索引(&R)', self)
        rebuild_index_action.triggered.connect(self.rebuild_index)

        exit_action = QAction('退出(&Q)', self)
        exit_action.triggered.connect(self.close)

        file_menu.addAction(import_action)
        file_menu.addAction(import_folder_action)
        file_menu.addAction(rebuild_index_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        edit_menu = menu_bar.addMenu('编辑(&E)')
        search_menu = menu_bar.addMenu('搜索(&S)')
        view_menu = menu_bar.addMenu('视图(&V)')
        help_menu = menu_bar.addMenu('帮助(&H)')
    def create_tool_bar(self):
        pass
    def create_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.statusBar())
        self.status_bar.showMessage('就绪')
    def connect_signals(self):
        self.left_panel.document_selected.connect(self.on_document_selected)
        self.left_panel.import_requested.connect(self.import_files)
        self.left_panel.document_import_requested.connect(self.import_folder)
        self.center_panel.document_updated.connect(self.on_document_updated)
        self.center_panel.import_requested.connect(self.import_files)
        self.right_panel.document_modified.connect(self.on_document_modified)
    def on_document_selected(self, document_id):
        self.load_document(document_id)
    def on_category_changed(self, category_id):
        self.center_panel.load_documents(category_id)
    def on_document_updated(self, document_id):
        self.load_document(document_id)
    def on_document_modified(self):
        if self.current_document:
            self.load_document(self.current_document)
    def load_document(self, document_id):
        self.current_document = document_id
        self.center_panel.load_document(document_id)
        self.right_panel.load_document(document_id)
    def check_first_run(self):
        first_run = self.settings.value('first_run', True)
        if first_run:
            self.show_welcome_dialog()

    def show_welcome_dialog(self):
        dialog = WelcomeDialog(self)
        result = dialog.exec()
        if result == QDialog.Accepted:
            choice = dialog.get_choice()
            if choice == 0:
                self.import_files()
            elif choice == 1:
                self.left_panel.add_category()
        self.settings.setValue('first_run', False)

    def import_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            '选择要导入的文件',
            '',
            '支持的文件 (*.md *.txt *.pdf);;Markdown (*.md);;文本文件 (*.txt);;PDF文件 (*.pdf);;所有文件 (*.*)'
        )
        if not files:
            return

        category_id = self._select_category()
        if category_id is not None:
            self._start_import(files, category_id)

    def import_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            '选择要导入的文件夹',
            '',
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )
        if not folder:
            return

        files = []
        folder_path = Path(folder)
        for ext in ['*.md', '*.txt', '*.pdf']:
            files.extend([str(f) for f in folder_path.rglob(ext)])

        if not files:
            QMessageBox.information(self, '提示', '所选文件夹中没有支持的文件')
            return

        category_id = self._select_category()
        if category_id is not None:
            self._start_import(files, category_id)

    def _select_category(self):
        categories = self.category_service.get_root_categories()
        if not categories:
            result = self.category_service.create_category('默认分类')
            if result['success']:
                self.left_panel.load_categories()
                return result['category']['id']
            else:
                QMessageBox.warning(self, '警告', result['error'])
                return None

        items = ['根分类'] + [cat['name'] for cat in categories]
        category_ids = [None] + [cat['id'] for cat in categories]

        from PySide6.QtWidgets import QInputDialog
        item, ok = QInputDialog.getItem(
            self,
            '选择分类',
            '请选择要导入到的分类:',
            items,
            0,
            False
        )
        if ok and item:
            index = items.index(item)
            return category_ids[index]
        return None

    def _start_import(self, files, category_id):
        total = len(files)
        progress = QProgressDialog('正在准备导入...', '取消', 0, total, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.setWindowTitle('导入文件')
        progress.show()

        self.import_worker = ImportWorker(files, category_id)
        self.import_worker.progress_updated.connect(
            lambda value, msg: self._on_import_progress(progress, value, msg)
        )
        self.import_worker.finished.connect(
            lambda results: self._on_import_finished(progress, results)
        )
        progress.canceled.connect(self.import_worker.terminate)
        self.import_worker.start()

    def _on_import_progress(self, progress, value, msg):
        progress.setValue(value)
        progress.setLabelText(msg)

    def _on_import_finished(self, progress, results):
        progress.hide()
        success = len(results['success'])
        skipped = len(results['skipped'])
        failed = len(results['failed'])

        msg = f'导入完成:\n成功: {success} 个\n跳过: {skipped} 个\n失败: {failed} 个'
        if failed > 0:
            QMessageBox.warning(self, '导入完成', msg)
        else:
            QMessageBox.information(self, '导入完成', msg)

        self.left_panel.refresh()
        self.status_bar.showMessage(f'导入完成 - 成功: {success}, 跳过: {skipped}, 失败: {failed}')

    def rebuild_index(self):
        reply = QMessageBox.question(
            self,
            '确认重建',
            '确定要重建全文索引吗？\n这可能需要一些时间，具体取决于文档数量。',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            result = self.document_service.rebuild_index()
            if result['success']:
                QMessageBox.information(self, '完成', result['message'])
                self.status_bar.showMessage('索引重建完成')
            else:
                QMessageBox.warning(self, '错误', result.get('error', '重建失败'))
    def load_settings(self):
        geometry = self.settings.value('geometry')
        if geometry:
            self.restoreGeometry(geometry)
        window_state = self.settings.value('window_state')
        if window_state:
            self.restoreState(window_state)
    def closeEvent(self, event):
        self.settings.setValue('geometry', self.saveGeometry())
        self.settings.setValue('window_state', self.saveState())
        event.accept()
    def show_message(self, message, timeout=3000):
        self.status_bar.showMessage(message, timeout)
    def show_error(self, title, message):
        QMessageBox.critical(self, title, message)
    def show_confirmation(self, title, message):
        reply = QMessageBox.question(self, title, message, QMessageBox.Yes | QMessageBox.No)
        return reply == QMessageBox.Yes
