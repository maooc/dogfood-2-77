import os
from pathlib import Path
from dataclasses import dataclass
from typing import Optional


@dataclass
class AppConfig:
    APP_NAME: str = "Knowledge Base"
    APP_VERSION: str = "1.0.0"
    ORGANIZATION: str = "KnowledgeBase"
    
    WINDOW_MIN_WIDTH: int = 1200
    WINDOW_MIN_HEIGHT: int = 800
    WINDOW_DEFAULT_WIDTH: int = 1400
    WINDOW_DEFAULT_HEIGHT: int = 900
    
    SIDEBAR_MIN_WIDTH: int = 200
    SIDEBAR_DEFAULT_WIDTH: int = 280
    INFO_PANEL_MIN_WIDTH: int = 220
    INFO_PANEL_DEFAULT_WIDTH: int = 300
    
    DB_FILENAME: str = "knowledge.db"
    INDEX_DIRNAME: str = "index"
    
    SUPPORTED_EXTENSIONS: tuple = (".md", ".txt", ".pdf")
    IMPORT_EXTENSIONS: tuple = ("Markdown Files (*.md)", "Text Files (*.txt)", "PDF Files (*.pdf)", "All Files (*)")
    
    SEARCH_RESULTS_LIMIT: int = 100
    AUTO_SAVE_DELAY: int = 1000
    
    @property
    def data_dir(self) -> Path:
        if os.name == 'nt':
            base = Path(os.environ.get('APPDATA', '~'))
        else:
            base = Path.home() / '.local' / 'share'
        
        data_path = base / self.ORGANIZATION / self.APP_NAME
        data_path.mkdir(parents=True, exist_ok=True)
        return data_path
    
    @property
    def db_path(self) -> Path:
        return self.data_dir / self.DB_FILENAME
    
    @property
    def index_path(self) -> Path:
        path = self.data_dir / self.INDEX_DIRNAME
        path.mkdir(parents=True, exist_ok=True)
        return path


config = AppConfig()
