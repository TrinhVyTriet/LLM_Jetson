from typing import List
from io import BytesIO
import requests
from pypdf import PdfReader
from models.raw_document import RawDocument

class PDFLoader:

    def __init__(self, file_path: str):
        self.file_path = file_path

    def _is_url(self) -> bool:
        # Kiểm tra xem file_path có phải là URL HTTP hay không.
        return self.file_path.startswith("http://") or self.file_path.startswith("https://")

    def load(self) -> List[RawDocument]:
        # Đọc file PDF và trích xuất văn bản. Hỗ trợ cả URL HTTP lẫn local path.
        if self._is_url():
            response = requests.get(self.file_path, timeout=30)
            response.raise_for_status()
            pdf_stream = BytesIO(response.content)
            reader = PdfReader(pdf_stream)
        else:
            reader = PdfReader(self.file_path)

        text = ""

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        doc = RawDocument(
            source=self.file_path,
            title=self.file_path.split("/")[-1],
            content=text,
        )

        return [doc]