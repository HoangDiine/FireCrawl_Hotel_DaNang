# Cẩm nang Thiết kế Bộ dữ liệu & Hướng dẫn Cào Dữ liệu Khách sạn Đà Nẵng (Booking.com)

Tài liệu này là cẩm nang hướng dẫn đầy đủ từ cấu trúc dữ liệu, cấu trúc thư mục, selectors định vị cho đến code mẫu để cào và parse ngoại tuyến (offline) dữ liệu khách sạn Booking.com khu vực Đà Nẵng mà **không sử dụng LLM**.

---

## 1. THIẾT LẬP MÔI TRƯỜNG & THƯ MỤC CẤU TRÚC

### Thư mục dự án khuyến nghị:
```text
hotel_scraper_project/
├── raw_html/
│   ├── search_pages/     # Lưu trữ HTML thô của các trang danh sách tìm kiếm (phân trang)
│   └── hotels/           # Lưu trữ HTML thô chi tiết của từng khách sạn
├── hotel_warehouse.db    # Cơ sở dữ liệu SQLite Star Schema
├── requirements.txt      # Định nghĩa các thư viện cần thiết
└── hotel_scraper_pipeline.md  # Tài liệu hướng dẫn này
```

### File `requirements.txt`
```text
firecrawl-py>=1.0.0
beautifulsoup4>=4.12.0
lxml>=4.9.0
python-dotenv>=1.0.0
```

---

## 2. CHI TIẾT BỘ DỮ LIỆU & SELECTORS ĐỊNH VỊ

Dưới đây là chi tiết các trường dữ liệu theo mô hình **Star Schema** cùng với chiến lược bóc tách bằng CSS Selector/HTML Parser.

### 📍 Bảng Dim_Location (Thông tin khu vực)
*Nguồn dữ liệu:* Block thông tin xung quanh khách sạn (`div[data-testid="poi-block"]` hoặc `#surroundings_block`).

| Tên trường | Kiểu dữ liệu | CSS Selector / Thuật toán gợi ý | Mô tả & Dữ liệu mẫu |
| :--- | :--- | :--- | :--- |
| `hotel_id` (PK) | VARCHAR | Khóa chính tham chiếu từ `Dim_Hotel` | `the-grace-an-thuong-amp-apartment` |
| `address` | TEXT | `div[data-testid="PropertyHeaderAddressDesktop-wrapper"] .cb4b7a25d9` | Địa chỉ: `"17 An Thượng 32, Đà Nẵng"` |
| `top_attractions` | TEXT | Block `poi-block` chứa `h3:contains("Địa điểm tham quan hàng đầu")` -> thẻ `li` | Địa điểm tham quan: `Cầu sông Hàn (4 km)` |
| `natural_beauty` | TEXT | Block `poi-block` chứa `h3:contains("Cảnh đẹp thiên nhiên")` -> thẻ `li` | Thiên nhiên: `Ngũ Hành Sơn (2,2 km)` |
| `nearest_airports`| TEXT | Block `poi-block` chứa `h3:contains("Các sân bay gần nhất")` -> thẻ `li` | Sân bay: `Sân bay Quốc tế Đà Nẵng (6 km)` |
| `restaurants_cafes`| TEXT| Block `poi-block` chứa `h3:contains("Nhà hàng & quán cà phê")` -> thẻ `li`| Nhà hàng & Cafe: `Homestay Sea Kite (20 m)` |
| `beaches_in_area` | TEXT | Block `poi-block` chứa `h3:contains("Các bãi biển trong khu vực")` -> thẻ `li`| Bãi biển: `Bãi biển Mỹ Khê (450 m)` |
| `public_transport`| TEXT | Block `poi-block` chứa `h3:contains("Phương tiện công cộng")` -> thẻ `li` | Phương tiện: `Bến xe Buýt (10 km)` |

---

### 🏨 Bảng Dim_Hotel (Thông tin khách sạn)
*Nguồn dữ liệu:* Khung thông tin đầu trang và mô tả chi tiết của khách sạn.

| Tên trường | Kiểu dữ liệu | CSS Selector / Thuật toán gợi ý | Mô tả & Dữ liệu mẫu |
| :--- | :--- | :--- | :--- |
| `hotel_id` (PK) | VARCHAR | Lấy từ phần slug của URL | `the-grace-an-thuong-amp-apartment` |
| `hotel_name` | VARCHAR | `h2.pp-header__title` | Tên khách sạn: `"THE GRACE..."` |
| `description` | TEXT | `p[data-testid="property-description"]` | Mô tả khách sạn |
| `stars_rating` | VARCHAR | `button[data-testid="quality-rating"] span[data-testid="rating-stars"]` -> Lấy thuộc tính `aria-label` | Số sao xếp hạng: `"4 trên 5 sao"` |
| `review_count` | INTEGER | `div[data-testid="review-score-right-component"] .eaa8455879` | Số lượng đánh giá: `69` |
| `popular_facilities`| TEXT| Duyệt danh sách tiện nghi `ul.e9f7361569 li .f6b6d2a959` | Các tiện nghi nổi bật (gộp thành chuỗi) |
| `property_type` | VARCHAR | Thẻ cuối cùng của breadcrumb: `ol[data-testid="breadcrumb-list"] li:last-child span` | Loại hình lưu trú: `Khách sạn` hoặc `Căn hộ` |

---

### ⭐️ Bảng Dim_Review (Điểm đánh giá chi tiết)
*Nguồn dữ liệu:* Khung điểm chi tiết tại khu vực đánh giá (`ReviewSubscoresDesktop`).

| Tên trường | Kiểu dữ liệu | CSS Selector / Thuật toán gợi ý | Mô tả & Dữ liệu mẫu |
| :--- | :--- | :--- | :--- |
| `review_id` (PK) | INTEGER | Tự động tăng (Auto Increment) | Khóa chính bảng Review |
| `hotel_id` (FK) | VARCHAR | Liên kết ngoại đến `Dim_Hotel` | `the-grace-an-thuong-amp-apartment` |
| `staff_score` | DECIMAL | Tìm khối chứa `"Nhân viên phục vụ"` -> trích xuất class `.f87e152973` | Điểm phục vụ: `9.2` |
| `facilities_score`| DECIMAL | Tìm khối chứa `"Tiện nghi"` -> trích xuất class `.f87e152973` | Điểm tiện nghi: `8.6` |
| `cleanliness_score`| DECIMAL| Tìm khối chứa `"Sạch sẽ"` -> trích xuất class `.f87e152973` | Điểm sạch sẽ: `8.9` |
| `comfort_score` | DECIMAL | Tìm khối chứa `"Thoải mái"` -> trích xuất class `.f87e152973` | Điểm thoải mái: `8.9` |
| `value_for_money_score`| DECIMAL| Tìm khối chứa `"Đáng giá tiền"` -> trích xuất class `.f87e152973` | Điểm đáng giá: `8.8` |
| `location_score` | DECIMAL | Tìm khối chứa `"Địa điểm"` -> trích xuất class `.f87e152973` | Điểm vị trí: `9.2` |
| `free_wifi_score`| DECIMAL | Tìm khối chứa `"WiFi miễn phí"` -> trích xuất class `.f87e152973` | Điểm Wifi: `6.3` |
| `average_score` | DECIMAL | `div[data-testid="review-score-component"] .dff2e52086` | Điểm trung bình: `9.3` |

---

### 🛏️ Bảng Dim_RoomType (Loại phòng)
*Nguồn dữ liệu:* Thẻ dòng phòng trong bảng giá vé (`#hprt-table tbody tr`).

| Tên trường | Kiểu dữ liệu | CSS Selector / Thuật toán gợi ý | Mô tả & Dữ liệu mẫu |
| :--- | :--- | :--- | :--- |
| `room_type_id` (PK)| VARCHAR | Tổ hợp `hotel_id` + tên phòng viết thường không dấu | `the-grace_can-ho-1-phong-ngu` |
| `hotel_id` (FK) | VARCHAR | Liên kết ngoại đến `Dim_Hotel` | `the-grace-an-thuong-amp-apartment` |
| `room_type_name` | VARCHAR | `.hprt-roomtype-link span` | Tên phòng: `"Căn Hộ 1 Phòng Ngủ"` |
| `bed_types` | VARCHAR | `.appartment-bed-types-wrapper .room-config li` | Loại giường: `"1 giường đôi lớn"` |
| `max_guests` | INTEGER | Đếm số thẻ `i` trong class `.hprt-table-cell-occupancy .c-occupancy-icons__adults` | Số người tối đa: `2` |

---

### 💰 Bảng Fact_Booking (Giá đặt phòng)
*Nguồn dữ liệu:* Các ô thông tin về giá nằm trong dòng phòng (`#hprt-table tbody tr`).

| Tên trường | Kiểu dữ liệu | CSS Selector / Thuật toán gợi ý | Mô tả & Dữ liệu mẫu |
| :--- | :--- | :--- | :--- |
| `booking_id` (PK) | INTEGER | Tự động tăng (Auto Increment) | Khóa chính bảng Fact |
| `hotel_id` (FK) | VARCHAR | Liên kết ngoại đến `Dim_Hotel` | `the-grace-an-thuong-amp-apartment` |
| `room_type_id` (FK)| VARCHAR | Liên kết ngoại đến `Dim_RoomType` | `the-grace_can-ho-1-phong-ngu` |
| `original_price` | DECIMAL | Lấy từ `.bui-price-display__original` -> Xóa chữ VND/dấu chấm | Giá gốc: `1878300.0` |
| `current_price` | DECIMAL | Lấy từ `.bui-price-display__value span` -> Xóa chữ VND/dấu chấm | Giá bán: `1301662.0` |
| `discount` | DECIMAL | Tính toán: `original_price - current_price` | Mức giảm giá: `576638.0` |
| `taxes_included` | BOOLEAN | Nếu `.prd-taxes-and-fees-under-price` có chứa chữ "Đã bao gồm thuế" -> `True` (1), ngược lại `False` (0) | Trạng thái thuế phí |
| `extracted_at` | TIMESTAMP | Tự động sinh thời gian cào tại Python: `datetime.now()` | Thời điểm chạy ETL |

---

## 3. URL VÀ CƠ CHẾ PHÂN TRANG (KHU VỰC ĐÀ NẴNG)

*   **URL Trang tìm kiếm gốc Đà Nẵng:**
    `https://www.booking.com/searchresults.vi.html?dest_id=-3712125&dest_type=city`
*   **Tham số phân trang:**
    Sử dụng tham số `&offset=X` (trong đó X tăng dần theo cấp số cộng 25: `0, 25, 50, 75,...`).
*   **Quy tắc rút gọn link khách sạn:**
    Mỗi khi trích xuất được link từ trang tìm kiếm, hãy cắt bỏ các query parameter đứng sau dấu hỏi chấm (`?`) để thu được link tĩnh duy nhất.
    *   *Link gốc:* `https://www.booking.com/hotel/vn/the-grace.vi.html?label=gen173nr...`
    *   *Link rút gọn:* `https://www.booking.com/hotel/vn/the-grace.vi.html`
