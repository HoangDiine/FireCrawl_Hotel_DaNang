# Dự án Cào Dữ liệu Khách sạn Đà Nẵng bằng Firecrawl (Booking.com)

Dự án này là một hệ thống thu thập, xử lý và lưu trữ dữ liệu thông tin khách sạn tại Đà Nẵng từ nguồn Booking.com. Hệ thống sử dụng **Firecrawl API** để cào dữ liệu (vượt qua các cơ chế phòng chống bot của Booking.com), trích xuất thông tin chi tiết bằng BeautifulSoup4, sau đó lưu trữ vào cơ sở dữ liệu SQLite theo mô hình **Kho dữ liệu (Data Warehouse)** chuẩn Schema hình sao (Star Schema).

---

## 🌟 Các tính năng chính

1. **Cào dữ liệu thông minh qua Firecrawl**: Sử dụng dịch vụ Firecrawl để cào trang tìm kiếm và chi tiết của khách sạn một cách ổn định, tự động cuộn trang và chờ tải dữ liệu động (actions scroll & wait).
2. **Hỗ trợ cào dữ liệu quy mô lớn (500+ khách sạn)**:
   - Tích hợp bộ lọc phân loại khách sạn theo số sao (1-5 sao và không xếp hạng).
   - Tự động phân trang để tránh giới hạn hiển thị của Booking.com, đảm bảo thu thập tối thiểu 500 khách sạn độc nhất.
3. **Mô hình hóa dữ liệu (Star Schema)**: Dữ liệu được tổ chức theo chuẩn Kho dữ liệu nhằm phục vụ phân tích (Analytics & BI) bao gồm 1 bảng Fact và 4 bảng Dimension.
4. **Cơ chế Cache Offline**: Lưu trữ dữ liệu HTML thô đã tải xuống máy local. Khi chạy lại pipeline, hệ thống sẽ ưu tiên đọc file offline để tiết kiệm chi phí gọi API (credits) của Firecrawl.
5. **Xuất báo cáo tự động**: Hỗ trợ xuất dữ liệu từ các bảng SQLite ra file CSV tương thích tốt với Excel (sử dụng định dạng `utf-8-sig` để hiển thị tiếng Việt không bị lỗi font).
6. **Kiểm tra & Xác thực dữ liệu**: Cung cấp công cụ chạy dòng lệnh nhanh để đếm số bản ghi và hiển thị ví dụ dữ liệu của từng bảng.

---

## 📂 Cấu trúc thư mục dự án

```text
hotel_scraper_project/
│
├── .env                  # Tệp lưu biến môi trường (API Key, API URL) [BẢO MẬT - ĐÃ IGNORE]
├── .gitignore            # Danh sách các tệp/thư mục không đưa lên git
├── requirements.txt      # Danh sách các thư viện Python phụ thuộc
├── hotel_warehouse.db    # Cơ sở dữ liệu SQLite lưu trữ dữ liệu [ĐÃ IGNORE]
│
├── db_setup.py           # Khởi tạo cấu trúc các bảng dữ liệu SQLite & di chuyển dữ liệu (migration)
├── scraper.py            # Giao tiếp API Firecrawl, tải và lưu HTML (tìm kiếm & chi tiết)
├── parser.py             # Trích xuất dữ liệu từ HTML bằng BeautifulSoup4
├── pipeline.py           # Điều phối toàn bộ quy trình cào, parse và lưu vào Database
├── export_to_csv.py      # Xuất dữ liệu các bảng từ SQLite ra CSV (thư mục csv_exports/)
├── verify_db.py          # Kiểm tra nhanh số lượng dữ liệu đã lưu trong Database
│
├── raw_html/             # Thư mục chứa HTML thô tải về (để cache offline) [ĐÃ IGNORE]
│   ├── search_pages/     # HTML các trang tìm kiếm danh sách khách sạn
│   └── hotels/           # HTML chi tiết từng khách sạn
│
└── csv_exports/          # Các tệp CSV được xuất ra từ SQLite [ĐÃ IGNORE]
```

---

## 🗄️ Kiến trúc Cơ sở Dữ liệu (Star Schema)

Cơ sở dữ liệu SQLite (`hotel_warehouse.db`) được thiết kế tối ưu cho phân tích báo cáo:

```mermaid
erDiagram
    Dim_Hotel ||--o| Dim_Location : "1-1 (hotel_id)"
    Dim_Hotel ||--o{ Dim_Review : "1-N (hotel_id)"
    Dim_Hotel ||--o{ Dim_RoomType : "1-N (hotel_id)"
    Dim_Hotel ||--o{ Fact_Booking : "1-N (hotel_id)"
    Dim_RoomType ||--o{ Fact_Booking : "1-N (room_type_id)"

    Dim_Hotel {
        TEXT hotel_id PK
        TEXT hotel_name
        TEXT description
        TEXT stars_rating
        INTEGER review_count
        TEXT popular_facilities
        TEXT property_type
        TEXT hotel_policies
    }

    Dim_Location {
        TEXT hotel_id PK, FK
        TEXT address
        TEXT top_attractions
        TEXT natural_beauty
        TEXT nearest_airports
        TEXT restaurants_cafes
        TEXT beaches_in_area
        TEXT public_transport
        TEXT whats_nearby
    }

    Dim_Review {
        INTEGER review_id PK
        TEXT hotel_id FK
        REAL staff_score
        REAL facilities_score
        REAL cleanliness_score
        REAL comfort_score
        REAL value_for_money_score
        REAL location_score
        REAL free_wifi_score
        REAL average_score
    }

    Dim_RoomType {
        TEXT room_type_id PK
        TEXT hotel_id FK
        TEXT room_type_name
        TEXT bed_types
        INTEGER max_guests
    }

    Fact_Booking {
        INTEGER booking_id PK
        TEXT hotel_id FK
        TEXT room_type_id FK
        REAL original_price
        REAL current_price
        REAL discount
        INTEGER taxes_included
        TEXT extracted_at
    }
```

---

## 🛠️ Hướng dẫn cài đặt & Cấu hình

### 1. Yêu cầu hệ thống
* Python 3.8 trở lên.
* Khóa Firecrawl API (Đăng ký tại [Firecrawl.dev](https://firecrawl.dev)).

### 2. Cài đặt các thư viện cần thiết
Mở terminal tại thư mục dự án và cài đặt:
```bash
pip install -r requirements.txt
```

### 3. Thiết lập biến môi trường
Tạo một tệp tên `.env` tại thư mục gốc của dự án (nằm trong thư mục `hotel_scraper_project/`) với nội dung sau:
```ini
FIRECRAWL_API_KEY=fc-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # Điền API Key của bạn
FIRECRAWL_API_URL=https://api.firecrawl.dev           # Hoặc URL local nếu tự host
```

---

## 🚀 Hướng dẫn sử dụng

### 1. Khởi tạo Cơ sở Dữ liệu trống
Để tạo cấu trúc bảng trước khi cào:
```bash
python db_setup.py
```

### 2. Chạy Pipeline cào dữ liệu
Hệ thống hỗ trợ 2 chế độ cào chính trong tệp `pipeline.py`:

* **Chế độ cào nhanh theo bộ lọc sao (Khuyên dùng để lấy số lượng lớn)**:
  Cào tuần tự các khách sạn theo phân hạng sao (1-5 sao và Không xếp hạng). Chế độ này tối ưu hóa việc phân trang của Booking.com để thu thập ít nhất 500 khách sạn độc nhất.
  ```bash
  python pipeline.py
  ```
  *(Mặc định chạy hàm `run_search_pipeline()` khi thực thi trực tiếp).*

* **Chế độ cào sâu chi tiết (Thu thập phòng & địa điểm ngoại tuyến)**:
  Tải trang danh sách tìm kiếm, tìm ra các link khách sạn, sau đó tải sâu HTML chi tiết của từng khách sạn để bóc tách thông tin phòng và tiện ích chi tiết nhất.
  Bạn có thể gọi hàm `run_pipeline(num_pages=3)` trong code để kích hoạt chế độ này.

### 3. Kiểm tra dữ liệu trong database
Để xem nhanh số dòng của mỗi bảng và ví dụ một bản ghi:
```bash
python verify_db.py
```

### 4. Xuất dữ liệu ra các file CSV
Hệ thống tự động xuất CSV sau khi chạy xong pipeline. Nếu bạn muốn xuất thủ công dữ liệu hiện có trong Database:
```bash
python export_to_csv.py
```
Các tệp CSV kết quả sẽ nằm trong thư mục `csv_exports/` của dự án.
