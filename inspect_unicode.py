import sys
from bs4 import BeautifulSoup
import re
import unicodedata

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

soup = BeautifulSoup(open("raw_html/hotels/truong-tai.html", "r", encoding="utf-8").read(), "html.parser")

for el in soup.find_all(True):
    text = el.get_text(strip=True)
    if "Nhân viên" in text and len(text) < 50:
        print("Raw text:", text)
        print("NFC normalized:", unicodedata.normalize("NFC", text))
        print("Code points:", [hex(ord(c)) for c in text])
        parent = el.parent
        if parent:
            print("Parent text:", parent.get_text(" ", strip=True))
            numbers = re.findall(r'\d+[.,]\d+|\d+', parent.get_text(" ", strip=True))
            print("Numbers in parent:", numbers)
        break
