from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
                               QLabel, QLineEdit, QTabWidget, QListWidget, QListWidgetItem,
                               QFrame, QScrollArea, QMessageBox, QInputDialog)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QColor
from app.services import DocumentService, TagService, NoteService

class RightPanel(QWidget):
    document_modified = Signal()

    def __init__(self):
        super().__init__()
        self.document_service = DocumentService()
        self.tag_service = TagService()
        self.note_service = NoteService()
        self.current_document_id = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.North)

        self.info_tab = self.create_info_tab()
        self.tags_tab = self.create_tags_tab()
        self.notes_tab = self.create_notes_tab()

        self.tabs.addTab(self.info_tab, '信息')
        self.tabs.addTab(self.tags_tab, '标签')
        self.tabs.addTab(self.notes_tab, '备注')

        layout.addWidget(self.tabs)

    def create_info_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignTop)
        layout.setSpacing(16)

        summary_group = QVBoxLayout()
        summary_label = QLabel('摘要')
        summary_label.setStyleSheet('font-weight: bold; font-size: 14px;')
        self.summary_text = QTextEdit()
        self.summary_text.setMaximumHeight(150)
        self.summary_text.setPlaceholderText('暂无摘要...')
        summary_group.addWidget(summary_label)
        summary_group.addWidget(self.summary_text)

        self.save_summary_btn = QPushButton('保存摘要')
        self.save_summary_btn.clicked.connect(self.save_summary)
        summary_group.addWidget(self.save_summary_btn)

        stats_group = QVBoxLayout()
        stats_label = QLabel('统计信息')
        stats_label.setStyleSheet('font-weight: bold; font-size: 14px;')
        stats_group.addWidget(stats_label)

        stats_frame = QFrame()
        stats_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        stats_frame.setStyleSheet('background-color: #fafafa;')
        stats_layout = QVBoxLayout(stats_frame)

        self.file_type_label = QLabel('文件类型: -')
        self.file_path_label = QLabel('文件路径: -')
        self.file_path_label.setWordWrap(True)
        self.created_at_label = QLabel('创建时间: -')
        self.updated_at_label = QLabel('更新时间: -')
        self.read_count_label = QLabel('阅读次数: -')
        self.note_count_label = QLabel('备注数量: -')

        stats_layout.addWidget(self.file_type_label)
        stats_layout.addWidget(self.file_path_label)
        stats_layout.addWidget(self.created_at_label)
        stats_layout.addWidget(self.updated_at_label)
        stats_layout.addWidget(self.read_count_label)
        stats_layout.addWidget(self.note_count_label)

        stats_group.addWidget(stats_frame)

        layout.addLayout(summary_group)
        layout.addLayout(stats_group)

        return widget

    def create_tags_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignTop)
        layout.setSpacing(8)

        add_tag_layout = QHBoxLayout()
        self.new_tag_input = QLineEdit()
        self.new_tag_input.setPlaceholderText('输入新标签...')
        self.add_tag_btn = QPushButton('添加')
        self.add_tag_btn.clicked.connect(self.add_tag)
        self.add_tag_btn.setMaximumWidth(60)
        add_tag_layout.addWidget(self.new_tag_input)
        add_tag_layout.addWidget(self.add_tag_btn)
        layout.addLayout(add_tag_layout)

        tags_label = QLabel('当前文档标签')
        tags_label.setStyleSheet('font-weight: bold;')
        layout.addWidget(tags_label)

        self.tags_list = TagListWidget()
        self.tags_list.tag_removed.connect(self.remove_tag)
        layout.addWidget(self.tags_list)

        suggest_label = QLabel('推荐标签')
        suggest_label.setStyleSheet('font-weight: bold; margin-top: 16px;')
        layout.addWidget(suggest_label)

        self.suggest_tags_list = SuggestTagListWidget()
        self.suggest_tags_list.tag_clicked.connect(self.add_existing_tag)
        layout.addWidget(self.suggest_tags_list)

        return widget

    def create_notes_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(8)

        new_note_layout = QVBoxLayout()
        new_note_label = QLabel('添加新备注')
        new_note_label.setStyleSheet('font-weight: bold;')
        self.new_note_text = QTextEdit()
        self.new_note_text.setMaximumHeight(100)
        self.new_note_text.setPlaceholderText('输入备注内容...')
        self.add_note_btn = QPushButton('添加备注')
        self.add_note_btn.clicked.connect(self.add_note)
        new_note_layout.addWidget(new_note_label)
        new_note_layout.addWidget(self.new_note_text)
        new_note_layout.addWidget(self.add_note_btn)
        layout.addLayout(new_note_layout)

        notes_label = QLabel('备注列表')
        notes_label.setStyleSheet('font-weight: bold; margin-top: 16px;')
        layout.addWidget(notes_label)

        self.notes_list = NotesListWidget()
        self.notes_list.note_deleted.connect(self.delete_note)
        layout.addWidget(self.notes_list)

        return widget

    def load_document(self, document_id):
        self.current_document_id = document_id
        doc = self.document_service.get_document(document_id)

        if not doc:
            return

        self.summary_text.setPlainText(doc.summary or '')

        self.file_type_label.setText(f'文件类型: {doc.file_type or "-"}')
        self.file_path_label.setText(f'文件路径: {doc.file_path or "-"}')
        self.created_at_label.setText(f'创建时间: {doc.created_at.strftime("%Y-%m-%d %H:%M") if doc.created_at else "-"}')
        self.updated_at_label.setText(f'更新时间: {doc.updated_at.strftime("%Y-%m-%d %H:%M") if doc.updated_at else "-"}')
        self.read_count_label.setText(f'阅读次数: {doc.read_count}次')

        note_count = self.note_service.note_dao.count_by_document(document_id)
        self.note_count_label.setText(f'备注数量: {note_count}')

        self.load_tags(document_id)
        self.load_notes(document_id)
        self.load_suggest_tags()

    def load_tags(self, document_id):
        self.tags_list.clear()
        tags = self.tag_service.get_document_tags(document_id)
        for tag in tags:
            self.tags_list.add_tag(tag['id'], tag['name'], tag['color'])

    def load_suggest_tags(self):
        self.suggest_tags_list.clear()
        tags = self.tag_service.get_popular_tags(20)
        for tag in tags:
            self.suggest_tags_list.add_tag(tag['id'], tag['name'], tag['color'])

    def add_tag(self):
        if not self.current_document_id:
            return

        tag_name = self.new_tag_input.text().strip()
        if not tag_name:
            return

        result = self.tag_service.add_tags_to_document(self.current_document_id, [tag_name])
        if result['success']:
            self.load_tags(self.current_document_id)
            self.new_tag_input.clear()
            self.document_modified.emit()
        else:
            QMessageBox.warning(self, '警告', result['error'])

    def add_existing_tag(self, tag_id, tag_name):
        if not self.current_document_id:
            return

        self.tag_service.add_tag_to_document(tag_id, self.current_document_id)
        self.load_tags(self.current_document_id)
        self.document_modified.emit()

    def remove_tag(self, tag_id):
        if not self.current_document_id:
            return

        self.tag_service.remove_tag_from_document(tag_id, self.current_document_id)
        self.load_tags(self.current_document_id)
        self.document_modified.emit()

    def save_summary(self):
        if not self.current_document_id:
            return

        summary = self.summary_text.toPlainText()
        self.document_service.update_document(self.current_document_id, summary=summary)
        QMessageBox.information(self, '提示', '摘要已保存')
        self.document_modified.emit()

    def load_notes(self, document_id):
        self.notes_list.clear()
        result = self.note_service.get_notes_by_document(document_id)
        for note in result['notes']:
            self.notes_list.add_note(note['id'], note['content'], note['created_at'])

    def add_note(self):
        if not self.current_document_id:
            return

        content = self.new_note_text.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, '警告', '请输入备注内容')
            return

        result = self.note_service.create_note(self.current_document_id, content)
        if result['success']:
            self.load_notes(self.current_document_id)
            self.new_note_text.clear()
            note_count = self.note_service.note_dao.count_by_document(self.current_document_id)
            self.note_count_label.setText(f'备注数量: {note_count}')
            self.document_modified.emit()
        else:
            QMessageBox.warning(self, '警告', result['error'])

    def delete_note(self, note_id):
        self.note_service.delete_note(note_id)
        self.load_notes(self.current_document_id)
        note_count = self.note_service.note_dao.count_by_document(self.current_document_id)
        self.note_count_label.setText(f'备注数量: {note_count}')
        self.document_modified.emit()


class TagListWidget(QListWidget):
    tag_removed = Signal(int)

    def __init__(self):
        super().__init__()
        self.setFlow(QListWidget.LeftToRight)
        self.setWrapping(True)
        self.setSpacing(6)

    def add_tag(self, tag_id, name, color):
        item = QListWidgetItem(name)
        item.setData(Qt.UserRole, tag_id)
        item.setData(Qt.UserRole + 1, name)

        tag_widget = TagWidget(name, color)
        tag_widget.remove_clicked.connect(lambda tid=tag_id: self.tag_removed.emit(tid))

        item.setSizeHint(tag_widget.sizeHint())
        self.addItem(item)
        self.setItemWidget(item, tag_widget)


class TagWidget(QWidget):
    remove_clicked = Signal()

    def __init__(self, name, color):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        color_indicator = QWidget()
        color_indicator.setFixedSize(12, 12)
        color_indicator.setStyleSheet(f'''
            QWidget {{
                background-color: {color};
                border-radius: 6px;
            }}
        ''')

        name_label = QLabel(name)
        name_label.setStyleSheet('font-size: 13px;')

        remove_btn = QPushButton('×')
        remove_btn.setFixedSize(16, 16)
        remove_btn.setStyleSheet('''
            QPushButton {
                background-color: transparent;
                border: none;
                color: #999;
                font-size: 14px;
                font-weight: bold;
                padding: 0;
            }
            QPushButton:hover {
                color: #f44336;
            }
        ''')
        remove_btn.clicked.connect(self.remove_clicked.emit)

        layout.addWidget(color_indicator)
        layout.addWidget(name_label)
        layout.addWidget(remove_btn)

        self.setStyleSheet('''
            QWidget {
                background-color: #e3f2fd;
                border-radius: 12px;
            }
        ''')


class SuggestTagListWidget(QListWidget):
    tag_clicked = Signal(int, str)

    def __init__(self):
        super().__init__()
        self.setFlow(QListWidget.LeftToRight)
        self.setWrapping(True)
        self.setSpacing(6)

    def add_tag(self, tag_id, name, color):
        item = QListWidgetItem(name)
        item.setData(Qt.UserRole, tag_id)
        item.setData(Qt.UserRole + 1, name)

        tag_widget = SuggestTagWidget(name, color)
        tag_widget.clicked.connect(lambda tid=tag_id, tname=name: self.tag_clicked.emit(tid, tname))

        item.setSizeHint(tag_widget.sizeHint())
        self.addItem(item)
        self.setItemWidget(item, tag_widget)


class SuggestTagWidget(QWidget):
    clicked = Signal()

    def __init__(self, name, color):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        color_indicator = QWidget()
        color_indicator.setFixedSize(12, 12)
        color_indicator.setStyleSheet(f'''
            QWidget {{
                background-color: {color};
                border-radius: 6px;
            }}
        ''')

        name_label = QLabel(name)
        name_label.setStyleSheet('font-size: 13px;')

        layout.addWidget(color_indicator)
        layout.addWidget(name_label)

        self.setStyleSheet('''
            QWidget {
                background-color: #f5f5f5;
                border-radius: 12px;
            }
            QWidget:hover {
                background-color: #e0e0e0;
            }
        ''')

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class NotesListWidget(QListWidget):
    note_deleted = Signal(int)

    def add_note(self, note_id, content, created_at):
        item = QListWidgetItem()
        item.setData(Qt.UserRole, note_id)

        note_widget = NoteWidget(content, created_at)
        note_widget.delete_clicked.connect(lambda nid=note_id: self.note_deleted.emit(nid))

        item.setSizeHint(note_widget.sizeHint())
        self.addItem(item)
        self.setItemWidget(item, note_widget)


class NoteWidget(QWidget):
    delete_clicked = Signal()

    def __init__(self, content, created_at):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        header_layout = QHBoxLayout()
        time_label = QLabel(created_at.strftime("%Y-%m-%d %H:%M") if hasattr(created_at, 'strftime') else str(created_at))
        time_label.setStyleSheet('font-size: 12px; color: #999;')

        delete_btn = QPushButton('删除')
        delete_btn.setFixedSize(50, 24)
        delete_btn.setStyleSheet('''
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e53935;
            }
        ''')
        delete_btn.clicked.connect(self.delete_clicked.emit)

        header_layout.addWidget(time_label)
        header_layout.addStretch()
        header_layout.addWidget(delete_btn)

        content_label = QLabel(content)
        content_label.setWordWrap(True)
        content_label.setStyleSheet('font-size: 14px; line-height: 1.6;')

        layout.addLayout(header_layout)
        layout.addWidget(content_label)

        self.setStyleSheet('''
            QWidget {
                background-color: #fffde7;
                border-radius: 4px;
            }
        ''')
