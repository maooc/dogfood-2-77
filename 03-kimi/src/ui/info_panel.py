from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QScrollArea,
    QFrame, QGridLayout, QSizePolicy, QTextBrowser
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ..utils.styles import AppStyles
from ..utils.helpers import format_date, strip_markdown


class TagWidget(QWidget):
    removed = Signal(int)

    def __init__(self, tag_id: int, tag_name: str, parent=None):
        super().__init__(parent)
        self.tag_id = tag_id
        self._init_ui(tag_name)

    def _init_ui(self, tag_name: str):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 4, 4)
        layout.setSpacing(4)

        self.setStyleSheet(f"""
            background-color: {AppStyles.BG_TERTIARY};
            border-radius: 12px;
        """)

        label = QLabel(tag_name)
        label.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 12px;")
        layout.addWidget(label)

        remove_btn = QPushButton("×")
        remove_btn.setObjectName("iconButton")
        remove_btn.setFixedSize(16, 16)
        remove_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {AppStyles.TEXT_MUTED};
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                color: {AppStyles.ERROR_COLOR};
            }}
        """)
        remove_btn.clicked.connect(self._on_remove)
        layout.addWidget(remove_btn)

    def _on_remove(self):
        self.removed.emit(self.tag_id)


class InfoPanelWidget(QWidget):
    tag_added = Signal(str)
    tag_removed = Signal(int)
    note_saved = Signal(str)
    summary_saved = Signal(str)  # 新增：摘要保存信号

    def __init__(self, tag_model, note_model, document_model, parent=None):
        super().__init__(parent)
        self.tag_model = tag_model
        self.note_model = note_model
        self.document_model = document_model
        self.current_doc_id = None
        self._init_ui()

    def _init_ui(self):
        self.setObjectName("infoPanel")
        self.setStyleSheet(f"""
            #infoPanel {{
                background-color: {AppStyles.BG_SIDEBAR};
                border-left: 1px solid {AppStyles.BORDER_COLOR};
            }}
        """)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(20)

        # 文档信息
        info_section = self._create_section("文档信息")
        self.info_grid = QGridLayout()
        self.info_grid.setSpacing(8)
        self.info_grid.setColumnStretch(1, 1)

        self._add_info_row(0, "创建时间", "-")
        self._add_info_row(1, "更新时间", "-")
        self._add_info_row(2, "阅读次数", "-")
        self._add_info_row(3, "字数", "-")
        self._add_info_row(4, "类型", "-")

        info_section.layout().addLayout(self.info_grid)
        layout.addWidget(info_section)

        # 标签部分
        tags_section = self._create_section("标签")
        tags_layout = QVBoxLayout()
        tags_layout.setSpacing(8)

        self.tags_container = QWidget()
        self.tags_layout = QHBoxLayout(self.tags_container)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setSpacing(6)
        self.tags_layout.addStretch()
        tags_layout.addWidget(self.tags_container)

        add_tag_layout = QHBoxLayout()
        self.tag_input = QLineEdit()
        self.tag_input.setPlaceholderText("添加标签...")
        self.tag_input.returnPressed.connect(self._on_add_tag)
        add_tag_layout.addWidget(self.tag_input)

        add_tag_btn = QPushButton("+")
        add_tag_btn.setObjectName("iconButton")
        add_tag_btn.setFixedSize(28, 28)
        add_tag_btn.clicked.connect(self._on_add_tag)
        add_tag_layout.addWidget(add_tag_btn)

        tags_layout.addLayout(add_tag_layout)
        tags_section.layout().addLayout(tags_layout)
        layout.addWidget(tags_section)

        # 摘要部分
        summary_section = self._create_section("摘要")
        summary_layout = QVBoxLayout()
        summary_layout.setSpacing(8)

        # 摘要编辑区
        self.summary_edit = QTextEdit()
        self.summary_edit.setPlaceholderText("点击编辑摘要...")
        self.summary_edit.setMaximumHeight(100)
        self.summary_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {AppStyles.BG_PRIMARY};
                border: 1px solid {AppStyles.BORDER_COLOR};
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
                color: {AppStyles.TEXT_SECONDARY};
            }}
            QTextEdit:focus {{
                border-color: {AppStyles.PRIMARY_COLOR};
                color: {AppStyles.TEXT_PRIMARY};
            }}
        """)
        summary_layout.addWidget(self.summary_edit)

        # 摘要操作按钮
        summary_btn_layout = QHBoxLayout()

        self.auto_summary_btn = QPushButton("✨ 自动生成")
        self.auto_summary_btn.setObjectName("iconButton")
        self.auto_summary_btn.setToolTip("根据文档内容自动生成摘要")
        self.auto_summary_btn.clicked.connect(self._on_auto_generate_summary)
        summary_btn_layout.addWidget(self.auto_summary_btn)

        summary_btn_layout.addStretch()

        save_summary_btn = QPushButton("保存摘要")
        save_summary_btn.setObjectName("primaryButton")
        save_summary_btn.setFixedHeight(28)
        save_summary_btn.clicked.connect(self._on_save_summary)
        summary_btn_layout.addWidget(save_summary_btn)

        summary_layout.addLayout(summary_btn_layout)
        summary_section.layout().addLayout(summary_layout)
        layout.addWidget(summary_section)

        # 备注部分
        notes_section = self._create_section("备注")
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("添加个人备注...")
        self.notes_edit.setMaximumHeight(150)
        notes_section.layout().addWidget(self.notes_edit)

        save_note_btn = QPushButton("保存备注")
        save_note_btn.setObjectName("primaryButton")
        save_note_btn.clicked.connect(self._on_save_note)
        notes_section.layout().addWidget(save_note_btn)
        layout.addWidget(notes_section)

        layout.addStretch()

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _create_section(self, title: str) -> QFrame:
        section = QFrame()
        section.setFrameShape(QFrame.Shape.NoFrame)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("sidebarTitle")
        title_label.setStyleSheet(f"""
            font-size: 11px;
            font-weight: 600;
            color: {AppStyles.TEXT_MUTED};
            text-transform: uppercase;
        """)
        layout.addWidget(title_label)

        return section

    def _add_info_row(self, row: int, label: str, value: str):
        label_widget = QLabel(label + ":")
        label_widget.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 12px;")
        self.info_grid.addWidget(label_widget, row, 0)

        value_widget = QLabel(value)
        value_widget.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 12px;")
        value_widget.setObjectName(f"info_value_{row}")
        self.info_grid.addWidget(value_widget, row, 1)

    def set_document(self, doc: dict):
        self.current_doc_id = doc['id']

        # 更新信息
        created = doc.get('created_at', '-')
        updated = doc.get('updated_at', '-')
        read_count = doc.get('read_count', 0)
        word_count = doc.get('word_count', 0)
        content_type = doc.get('content_type', 'markdown')

        type_map = {
            'markdown': 'Markdown',
            'text': '纯文本',
            'pdf': 'PDF 文档'
        }
        type_str = type_map.get(content_type, content_type)

        self._update_info_value(0, format_date(created) if created != '-' else '-')
        self._update_info_value(1, format_date(updated) if updated != '-' else '-')
        self._update_info_value(2, str(read_count))
        self._update_info_value(3, f"{word_count} 字")
        self._update_info_value(4, type_str)

        # 更新摘要
        summary = doc.get('summary', '')
        self.summary_edit.setText(summary if summary else "")

        # 更新标签
        self.refresh_tags(doc['id'])

        # 更新备注
        notes = self.note_model.get_by_document(doc['id'])
        if notes:
            self.notes_edit.setText(notes[0]['content'])
        else:
            self.notes_edit.clear()

    def _update_info_value(self, row: int, value: str):
        widget = self.findChild(QLabel, f"info_value_{row}")
        if widget:
            widget.setText(value)

    def refresh_tags(self, doc_id: int = None):
        if doc_id is None:
            doc_id = self.current_doc_id

        if doc_id is None:
            return

        # 清除现有标签
        while self.tags_layout.count() > 1:
            item = self.tags_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # 添加标签
        tags = self.tag_model.get_by_document(doc_id)
        for tag in tags:
            tag_widget = TagWidget(tag['id'], tag['name'])
            tag_widget.removed.connect(self._on_tag_removed)
            self.tags_layout.insertWidget(self.tags_layout.count() - 1, tag_widget)

    def _on_add_tag(self):
        tag_name = self.tag_input.text().strip()
        if tag_name:
            self.tag_added.emit(tag_name)
            self.tag_input.clear()

    def _on_tag_removed(self, tag_id: int):
        self.tag_removed.emit(tag_id)

    def _on_save_summary(self):
        """保存摘要"""
        if self.current_doc_id:
            summary = self.summary_edit.toPlainText().strip()
            self.document_model.update(self.current_doc_id, summary=summary)
            self.summary_saved.emit(summary)

    def _on_auto_generate_summary(self):
        """自动生成摘要"""
        if not self.current_doc_id:
            return

        doc = self.document_model.get_by_id(self.current_doc_id)
        if not doc:
            return

        content = doc.get('content', '')
        if not content:
            return

        # 根据文档类型生成摘要
        content_type = doc.get('content_type', 'markdown')

        if content_type == 'pdf':
            # PDF 已经有分页标记，直接提取前几页
            lines = content.split('\n')
            summary_lines = []
            for line in lines[:30]:  # 取前30行
                if line.strip() and not line.startswith('--- 第'):
                    summary_lines.append(line)
            summary = ' '.join(summary_lines)[:300]
        else:
            # Markdown/Text: 清理后提取
            text = strip_markdown(content)
            # 取前300个字符
            summary = text[:300].strip()
            if len(text) > 300:
                summary += "..."

        self.summary_edit.setText(summary)

    def _on_save_note(self):
        content = self.notes_edit.toPlainText().strip()
        self.note_saved.emit(content)

    def update_favorite_status(self, is_favorite: bool):
        pass
