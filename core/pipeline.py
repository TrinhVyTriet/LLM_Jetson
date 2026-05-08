import json
import os
import re
from typing import List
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

    def save_output_docs(self, documents: List[Document], source: str, output_dir: str = "data/output") -> str:
        os.makedirs(output_dir, exist_ok=True)
        filename = self._source_to_filename(source)
        path = os.path.join(output_dir, f"{filename}.json")

        data = [{"page_content": doc.page_content, "metadata": doc.metadata} for doc in documents]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return path

    def save_cleaned_docs(self, clean_docs, path="data/cleaned/cleaned_documents.json"):
        data = [doc.to_json_serializable() for doc in clean_docs]

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def run(self, input_path_or_url, cleaner, chunker, save_cleaned=True) -> List[Document]:
        # Chạy toàn bộ pipeline cho 1 source đầu vào
        # Load
        loader = self.get_loader(input_path_or_url)
        raw_docs = loader.load() # List[RawDocument] vì 1 source có thể tạo ra nhiều doc (ví dụ web loader có thể crawl nhiều trang)

        # Clean
        clean_docs = cleaner.clean(raw_docs)

        # Save cleaned data
        if save_cleaned:
            self.save_cleaned_docs(clean_docs)

        # Chunk
        all_chunks = []

        for doc in clean_docs:
            chunks = chunker.chunk_document(doc)
            all_chunks.extend(chunks)

        # Convert to LangChain Document
        documents = [chunk.to_langchain_document() for chunk in all_chunks]

        return documents