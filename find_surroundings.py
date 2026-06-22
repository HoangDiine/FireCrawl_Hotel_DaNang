import os
import sys
from bs4 import BeautifulSoup

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def find_prices_in_all_cards():
    file_path = "raw_html/search_pages/search_offset_0_with_dates.html"
    if not os.path.exists(file_path):
        return
        
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()
        
    soup = BeautifulSoup(html, "html.parser")
    for idx, card in enumerate(soup.find_all(attrs={"data-testid": "property-card"})):
        title = card.find(attrs={"data-testid": "title"}).get_text(strip=True)
        # Tìm tất cả văn bản có chứa VND hoặc đ
        vnd_texts = []
        for tag in card.find_all(True):
            if tag.name in ["script", "style"]:
                continue
            text = tag.get_text(strip=True)
            if "VND" in text and len(text) < 100:
                vnd_texts.append(text)
        print(f"\n[{idx+1}] Khách sạn: {title}")
        print(f"  Các chuỗi VND tìm thấy: {list(set(vnd_texts))}")

if __name__ == "__main__":
    find_prices_in_all_cards()
