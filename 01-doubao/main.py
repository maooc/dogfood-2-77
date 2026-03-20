import sys
from PySide6.QtWidgets import QApplication
from app.ui import MainWindow
from app.models import init_db

def main():
    init_db()

    app = QApplication(sys.argv)
    app.setApplicationName('本地知识库')
    app.setApplicationVersion('1.0.0')

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == '__main__':
    main()
