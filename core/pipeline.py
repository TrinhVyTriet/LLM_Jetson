import json
import os
import re
from urllib.parse import urlparse
from langchain_core.documents import Document

from loaders.web_loader import WebLoader
from loaders.pdf_loader import PDFLoader
from loaders.text_loader import TextLoader
from loaders.markdown_loader import MarkdownLoader

class Pipeline:
    def get_loader(self, source: str):
        # Chọn loader phù hợp dựa trên loại nguồn dữ liệu.
        if source.startswith("http"):
            if source.endswith(".pdf"):
                return PDFLoader(source)
            if source.endswith(".txt"):
                return TextLoader(source)
            if source.endswith(".md"):
                return MarkdownLoader(source)
            # default web page
            return WebLoader(source)
        else:
            if source.endswith(".pdf"):
                return PDFLoader(source)
            if source.endswith(".txt"):
                return TextLoader(source)
            if source.endswith(".md"):
                return MarkdownLoader(source)

        raise ValueError(f"Unsupported source: {source}")

    def _source_to_filename(self, source: str) -> str:
        '''
        Convert source to filename
            For web, extract the last segment of the URL path
            For local files, extract the filename without extension
        '''
        if source.startswith("http"):
            parsed = urlparse(source)
            segments = [s for s in parsed.path.split("/") if s]
            slug = re.sub(r'\.\w+$', '', segments[-1]) if segments else parsed.netloc.replace(".", "_")
        else:
            slug = os.path.splitext(os.path.basename(source))[0]

        slug = re.sub(r'[^\w\-]', '_', slug)
        slug = re.sub(r'_+', '_', slug).strip('_')
        return slug or "output"

    def save_output_docs(self, documents, source: str, output_dir: str = "data/output") -> tuple[str, int]:
        os.makedirs(output_dir, exist_ok=True)
        filename = self._source_to_filename(source)
        path = os.path.join(output_dir, f"{filename}.jsonl")

        count = 0
        with open(path, "w", encoding="utf-8") as f:
            for doc in documents:
                data = {"page_content": doc.page_content, "metadata": doc.metadata}
                json.dump(data, f, ensure_ascii=False)
                f.write("\n")
                count += 1

        return path, count

    def _append_cleaned_doc(self, doc, path: str):
        with open(path, "a", encoding="utf-8") as f:
            json.dump(doc.to_json_serializable(), f, ensure_ascii=False)
            f.write("\n")

    def run(self, input_path_or_url, cleaner, chunker, save_cleaned=True):
        cleaned_path = "data/cleaned/cleaned_documents.jsonl"
        if save_cleaned:
            os.makedirs("data/cleaned", exist_ok=True)
            open(cleaned_path, "w", encoding="utf-8").close()  # truncate mỗi source mới

        loader = self.get_loader(input_path_or_url)

        for raw_doc in loader.load():
            clean_doc = cleaner.clean_document(raw_doc)
            if save_cleaned:
                self._append_cleaned_doc(clean_doc, cleaned_path)
            chunks = chunker.chunk_document(clean_doc)
            for chunk in chunks:
                yield chunk.to_langchain_document()