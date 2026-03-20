from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QComboBox, QCheckBox, QProgressBar,
    QFileDialog, QLineEdit
)
from PySide6.QtCore import Qt

from ..utils.styles import AppStyles


class ImportDialog(QDialog):
    def __init__(self, parent=None, dir_path: str = ""):
        super().__init__(parent)
        self.dir_path = dir_path
        self.setWindowTitle("导入设置")
        self.setFixedSize(400, 200)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # 路径显示
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("路径:"))
        path_edit = QLineEdit(self.dir_path)
        path_edit.setReadOnly(True)
        path_layout.addWidget(path_edit)
        layout.addLayout(path_layout)
        
        # 分类选择
        category_layout = QHBoxLayout()
        category_layout.addWidget(QLabel("分类:"))
        self.category_combo = QComboBox()
        self.category_combo.addItem("未分类", 1)
        # TODO: 加载实际分类
        category_layout.addWidget(self.category_combo)
        layout.addLayout(category_layout)
        
        # 递归选项
        self.recursive_check = QCheckBox("包含子文件夹")
        self.recursive_check.setChecked(True)
        layout.addWidget(self.recursive_check)
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("开始导入")
        ok_btn.setObjectName("primaryButton")
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)

    def get_selected_category(self) -> int:
        return self.category_combo.currentData()

    def is_recursive(self) -> bool:
        return self.recursive_check.isChecked()


class ProgressDialog(QDialog):
    def __init__(self, parent=None, title: str = "处理中"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(400, 120)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        
        self.status_label = QLabel("准备中...")
        layout.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)

    def set_progress(self, current: int, total: int):
        if total > 0:
            percentage = int((current / total) * 100)
            self.progress_bar.setValue(percentage)
            self.status_label.setText(f"处理中... {current}/{total}")

    def set_status(self, text: str):
        self.status_label.setText(text)
