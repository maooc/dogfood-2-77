from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

class BaseParser(ABC):
    @abstractmethod
    def parse(self, file_path: str) -> dict:
        pass

    @abstractmethod
    def get_title(self, content: str) -> str:
        pass

    @abstractmethod
    def get_summary(self, content: str, max_length: int = 200) -> str:
        pass

    def get_file_name(self, file_path: str) -> str:
        return Path(file_path).stem

    def validate_file(self, file_path: str) -> bool:
        path = Path(file_path)
        return path.exists() and path.is_file()

    def read_file(self, file_path: str, encoding: str = 'utf-8') -> Optional[str]:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    return f.read()
            except:
                return None
        except Exception:
            return None
