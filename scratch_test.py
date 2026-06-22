from datetime import datetime, timedelta
import os
import sys
from dotenv import load_dotenv
from firecrawl import FirecrawlApp
from bs4 import BeautifulSoup

# Đảm bảo in utf-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

API_KEY = os.getenv("FIRECRAWL_API_KEY", "")
app = FirecrawlApp(api_key=API_KEY)

# Lấy ngày của 14 ngày sau
checkin = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
checkout = (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d")

# Sử dụng khách sạn paracel-danang
url = f"https://www.booking.com/hotel/vn/paracel-danang.vi.html?checkin={checkin}&checkout={checkout}"
print(f"Đang cào thử với URL có ngày: {url}")

response = app.scrape(url, formats=["html"])
html = response.html if response else ""

if html:
    with open("paracel_with_dates.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Đã lưu file 'paracel_with_dates.html'")
    
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one("#hprt-table")
    print("Tìm thấy #hprt-table:", table is not None)
    if table:
        rows = table.select("tbody tr")
        print(f"Số lượng hàng (tr) trong bảng giá: {len(rows)}")
else:
    print("Lỗi: Không tải được HTML.")
