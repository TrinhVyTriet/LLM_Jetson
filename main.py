import argparse
import json
import os
from core.pipeline import Pipeline
from core.cleaner import DocumentCleaner
from core.chunker import Chunker

def load_config(file_path="config.json"):
    """Đọc cấu hình từ file JSON, trả về dict."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Không tìm thấy file cấu hình tại: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def parse_args():
    parser = argparse.ArgumentParser(
        description="RAG Data Pipeline — thu thập và tiền xử lý dữ liệu cho hệ thống RAG."
    )
    parser.add_argument(
        "urls",
        nargs="*",
        default=None,
        help="Một hoặc nhiều URL/đường dẫn file cần xử lý. Nếu bỏ trống, pipeline đọc danh sách nguồn từ config.json."
    )
    parser.add_argument(
        "--save-cleaned",
        action="store_true",
        default=None,
        help="Lưu tài liệu đã làm sạch ra cleaned_documents.json (ghi đè cài đặt trong config.json)."
    )
    return parser.parse_args()

def main():
    args = parse_args()

    # 1. Tải cấu hình
    try:
        config = load_config("config/config.json")
    except Exception as e:
        print(f"Lỗi khi đọc config: {e}")
        return

    # 2. Lấy tham số — CLI được ưu tiên hơn config.json
    pipeline_cfg = config.get("pipeline_settings", {})
    input_sources = args.urls if args.urls else pipeline_cfg.get("input_sources", [])
    save_cleaned = args.save_cleaned if args.save_cleaned is not None else pipeline_cfg.get("save_cleaned", False)

    chunk_cfg = config.get("chunking_params", {})
    c_size = chunk_cfg.get("chunk_size", 500)
    c_overlap = chunk_cfg.get("chunk_overlap", 100)

    if not input_sources:
        print("Không có nguồn dữ liệu nào. Thêm URL vào config.json hoặc truyền qua CLI: python main.py <url>")
        return

    if args.urls:
        print(f"[CLI] Chạy với {len(args.urls)} nguồn từ dòng lệnh.")
    else:
        print(f"[Config] Chạy với {len(input_sources)} nguồn từ config.json")

    # 3. Khởi tạo các component
    cleaner = DocumentCleaner()
    chunker = Chunker(chunk_size=c_size, chunk_overlap=c_overlap)
    pipeline = Pipeline()

    # 4. Vòng lặp xử lý từng URL để quản lý bộ nhớ Jetson
    for url in input_sources:
        print(f"\n>>> Đang xử lý nguồn: {url}")

        documents_generator = pipeline.run(
            input_path_or_url=url,
            cleaner=cleaner,
            chunker=chunker,
            save_cleaned=save_cleaned
        )

        output_path, doc_count = pipeline.save_output_docs(documents_generator, url)
        print(f"--- Đã tạo {doc_count} LangChain documents. Lưu tại: {output_path}")

    print("\n[Hoàn tất] Pipeline đã xử lý xong tất cả nguồn.")

if __name__ == "__main__":
    main()