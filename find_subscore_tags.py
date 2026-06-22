import sys
from bs4 import BeautifulSoup
import re

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

soup = BeautifulSoup(open("raw_html/hotels/truong-tai.html", "r", encoding="utf-8").read(), "html.parser")

print("Searching for elements containing 'Nhân' or 'phục' or 'phuc':")
for el in soup.find_all(True):
    text = el.get_text(strip=True)
    if ("Nhân" in text or "phục" in text or "phuc" in text) and len(text) < 150:
        print(f"Tag: {el.name}, Class: {el.get('class')}, Text: {text}")
