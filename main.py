import json
import os
from pipeline import Pipeline
from cleaner import DocumentCleaner
from chunker import Chunker

def load_config(file_path="config.json"):
    """Đọc cấu hình từ file JSON, trả về dict."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Không tìm thấy file cấu hình tại: {file_path}")
        
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def main():
    # Nguồn dữ liệu đầu vào
    # 1. Tải cấu hình (Xóa bỏ hardcode)
    try:
        config = load_config()
    except Exception as e:
        print(f"Lỗi khi đọc config: {e}")
        return

    # 2. Lấy tham số với giá trị mặc định để tránh crash
    pipeline_cfg = config.get("pipeline_settings", {})
    input_sources = pipeline_cfg.get("input_sources", [])
    save_cleaned = pipeline_cfg.get("save_cleaned", False)
    
    chunk_cfg = config.get("chunking_params", {})
    c_size = chunk_cfg.get("chunk_size", 500)
    c_overlap = chunk_cfg.get("chunk_overlap", 100)

    # 3. Khởi tạo các component
    cleaner = DocumentCleaner()
    chunker = Chunker(chunk_size=c_size, chunk_overlap=c_overlap)
    pipeline = Pipeline()

    # Lưu trữ kết quả tổng hợp
    all_docs = []

    # 4. Vòng lặp xử lý từng URL để quản lý bộ nhớ Jetson
    for url in input_sources:
        print(f"\n>>> Đang xử lý nguồn: {url}")
        
        # Chạy pipeline cho một URL duy nhất
        documents = pipeline.run(
            input_path_or_url=url,
            cleaner=cleaner,
            chunker=chunker,
            save_cleaned=save_cleaned
        )
        
        print(f"--- Đã tạo {len(documents)} LangChain documents từ nguồn này.")
        
        # Thêm vào danh sách tổng (Lưu ý RAM nếu danh sách URL quá dài)
        all_docs.extend(documents)

    print(f"\n[Hoàn tất] Tổng số LangChain Documents thu thập được: {len(all_docs)}")

    # Xem thử 3 document đầu
    for doc in all_docs[:3]:
        print("-----")
        print(f"Content preview: {doc.page_content[:200]}...")
        print(f"Metadata: {doc.metadata}")

if __name__ == "__main__":
    main()