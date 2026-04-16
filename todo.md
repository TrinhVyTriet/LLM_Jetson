# Danh sách công việc (TODO) dự án LLM_Jetson

*Dựa trên nhận xét và đề xuất cải tiến từ dự án pipeline RAG.*

## 1. Vấn đề cần xử lý 🔧

### 🔴 Critical
- [x] **Hỗ trợ HTTP cho loader .txt và .md:** Xử lý URL trực tiếp thay vì chỉ local path (Đã thêm hàm `_is_url()`).
- [x] **Hỗ trợ HTTP cho loader .pdf:** Xử lý nguồn URL (Đã thêm hàm `_is_url()`).
- [x] **Đồng bộ README:** Cập nhật lại tính năng attachment loading (Đã hoàn tất chỉnh sửa).

### 🟠 High
- [ ] **Tối ưu tốc độ Crawl:** Hiện crawl đang chạy tuần tự I/O blocking. Cần thay bằng Async HTTP Fetching.
- [ ] **Xử lý chịu lỗi mạng:** Bổ sung Rate Limiting và Retry tự động để xử lý lỗi 429 và rớt mạng.
- [ ] **Quản lý RAM (Jetson 8GB):** Sửa lỗi giữ quá nhiều bản sao dữ liệu trong RAM cùng lúc.
- [ ] **Cải thiện thuật toán Chunking:** Chunking theo ký tự có thể cắt rời các công thức tính toán. Cần tối ưu cho domain Toán.

### 🟡 Medium-Low
- [ ] **Chiến lược tạo doc_id:** Đổi sang hash nội dung thay vì URL để phục vụ incremental update.
- [x] **Linh hoạt đầu vào Input:** Không hardcode dữ liệu đầu vào trong `main.py` (Đã có `config.json`).
- [x] **Quản lý thư viện dependency:** Tạo `requirements.txt` đã khóa version cụ thể (Đã thêm).
- [x] **Đồng bộ tham số Chunking:** Khớp thông số `chunk_overlap` trên README với code (Đã thực hiện).

---

## 2. Đề xuất cải tiến hệ thống 🚀

- [ ] **Phát triển Smart URL Discovery:** Bỏ cách BFS thuần túy khi thu thập liên kết.
  - [ ] **Sitemap Discover:** Ưu tiên quét qua `sitemap.xml`, `robots.txt` trước để trích xuất thẻ `<loc>`.
  - [ ] **Fallback - BFS cải tiến:** Thêm set riêng biệt quản lý hàng đợi tránh lưu trữ trùng lặp nếu không có sitemap.
- [ ] **Chuyển sang Async HTTP Fetching:** Cho phép crawl đồng thời 5-10 trang, giảm thời gian thực thi (ví dụ: 500s xuống 50s).
- [ ] **Intelligent Content Extraction:** Thử nghiệm thư viện `trafilatura` thay cho việc dùng code lọc Boilerplate bằng `BeautifulSoup`.
- [ ] **Triển khai Semantic Chunking:** Ngắt đoạn theo điểm chuyển ý ngữ nghĩa thay vì ranh giới độ dài đếm ký tự cố định.
- [ ] **Giao diện dòng lệnh - CLI Interface:** Hỗ trợ người dùng nhập 1 URL qua CLI thay vì chỉ dùng config file.
- [x] **Thêm config file chứa các source urls:** Hỗ trợ chạy nhiều source được ghi trong config.json thay vì phải hardcode input source ở hàm main
- [ ] **Tối ưu RAM khi nhận nhiều URL:** Xây dựng logic lưu cấu trúc LangChain Documents xuống đĩa trong vòng for xử lý URL để tránh dồn đầy lên RAM.
- [x] **Hoàn thiện API Loaders tĩnh:** Thiết kế một cấu trúc nhận biết chung cho cả HTTP lẫn Local PATH.
