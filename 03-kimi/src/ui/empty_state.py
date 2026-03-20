from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QHBoxLayout, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ..utils.styles import AppStyles


class EmptyStateWidget(QWidget):
    import_clicked = Signal()
    create_sample_clicked = Signal()  # 新增：创建示例文档信号

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(24)

        # 图标
        self.icon_label = QLabel("📚")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 64px;")
        layout.addWidget(self.icon_label)

        # 标题
        self.title_label = QLabel("知识库")
        self.title_label.setObjectName("emptyStateTitle")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        layout.addWidget(self.title_label)

        # 描述
        self.desc_label = QLabel("开始整理你的知识资料")
        self.desc_label.setObjectName("emptyStateText")
        self.desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.desc_label.setWordWrap(True)
        layout.addWidget(self.desc_label)

        # 按钮容器
        btn_container = QWidget()
        btn_layout = QHBoxLayout(btn_container)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_layout.setSpacing(12)

        # 导入按钮
        self.import_btn = QPushButton("导入文件")
        self.import_btn.setObjectName("primaryButton")
        self.import_btn.setFixedSize(120, 36)
        self.import_btn.clicked.connect(self.import_clicked.emit)
        btn_layout.addWidget(self.import_btn)

        # 创建示例按钮
        self.sample_btn = QPushButton("创建示例")
        self.sample_btn.setFixedSize(120, 36)
        self.sample_btn.clicked.connect(self.create_sample_clicked.emit)
        btn_layout.addWidget(self.sample_btn)

        layout.addWidget(btn_container)

        # 提示
        self.tip_label = QLabel("支持 Markdown、TXT、PDF 格式")
        self.tip_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tip_label.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 12px;")
        layout.addWidget(self.tip_label)

        layout.addStretch()

    def set_welcome_mode(self):
        """首次启动 - 欢迎模式"""
        self.icon_label.setText("📚")
        self.title_label.setText("欢迎使用知识库")
        self.desc_label.setText("导入你的文档，开始构建个人知识库\n\n"
                               "你可以：\n"
                               "• 导入 Markdown、TXT、PDF 文件\n"
                               "• 创建分类整理文档\n"
                               "• 添加标签和备注\n"
                               "• 全文搜索快速定位")
        self.import_btn.setText("开始导入")
        self.import_btn.show()
        self.sample_btn.show()
        self.tip_label.setText("支持 Markdown、TXT、PDF 格式")
        self.tip_label.show()

    def set_empty_mode(self):
        """当前分类下无文档"""
        self.icon_label.setText("📝")
        self.title_label.setText("暂无文档")
        self.desc_label.setText("当前分类下没有文档\n点击导入按钮添加文档")
        self.import_btn.setText("导入文档")
        self.import_btn.show()
        self.sample_btn.hide()
        self.tip_label.hide()

    def set_search_empty_mode(self, query: str):
        """搜索无结果"""
        self.icon_label.setText("🔍")
        self.title_label.setText("未找到结果")
        self.desc_label.setText(f'没有找到与 "{query}" 相关的文档\n\n'
                               '建议：\n'
                               '• 检查关键词拼写\n'
                               '• 尝试使用更简短的关键词\n'
                               '• 使用标签筛选')
        self.import_btn.hide()
        self.sample_btn.hide()
        self.tip_label.setText("提示：可以使用标签名进行搜索")
        self.tip_label.show()

    def set_no_selection_mode(self):
        """未选择文档"""
        self.icon_label.setText("📖")
        self.title_label.setText("选择文档")
        self.desc_label.setText("从左侧列表选择一篇文档开始阅读\n\n"
                               "或者从左侧文件树中浏览分类")
        self.import_btn.hide()
        self.sample_btn.hide()
        self.tip_label.hide()

    def set_import_success_mode(self, count: int):
        """导入成功"""
        self.icon_label.setText("✅")
        self.title_label.setText("导入成功")
        self.desc_label.setText(f"成功导入 {count} 个文件\n\n"
                               "文档已添加到知识库中")
        self.import_btn.setText("继续导入")
        self.import_btn.show()
        self.sample_btn.hide()
        self.tip_label.hide()

    def set_all_documents_read_mode(self):
        """所有文档已读"""
        self.icon_label.setText("🎉")
        self.title_label.setText("太棒了！")
        self.desc_label.setText("你已经阅读了所有文档\n\n"
                               "继续导入新文档来扩充知识库吧")
        self.import_btn.setText("导入新文档")
        self.import_btn.show()
        self.sample_btn.hide()
        self.tip_label.hide()
