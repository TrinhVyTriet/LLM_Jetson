from typing import List
import requests

from models.raw_document import RawDocument

class MarkdownLoader:

    def __init__(self, file_path: str):
        self.file_path = file_path

    def _is_url(self) -> bool:
        # Kiểm tra xem file_path có phải là URL HTTP hay không.
        return self.file_path.startswith("http://") or self.file_path.startswith("https://")

    def load(self) -> List[RawDocument]:
        # Đọc file Markdown và trích xuất văn bản. Hỗ trợ cả URL HTTP lẫn local path.
        if self._is_url():
            response = requests.get(self.file_path, timeout=15)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            text = response.text
        else:
            with open(self.file_path, "r", encoding="utf-8") as f:
                text = f.read()

        doc = RawDocument(
            source=self.file_path,
            title=self.file_path.split("/")[-1],
            content=text,
        )

        return [doc]