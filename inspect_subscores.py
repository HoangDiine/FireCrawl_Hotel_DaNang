from bs4 import BeautifulSoup

soup = BeautifulSoup(open("raw_html/hotels/truong-tai.html", "r", encoding="utf-8").read(), "html.parser")

container = soup.select_one("[data-testid=review-subscores-desktop]")
if container:
    print("Found review subscores container!")
    # In ra tất cả các thẻ con có chứa text
    for el in container.find_all(True):
        if el.name in ["span", "div", "p"] and el.string:
            text = el.string.strip()
            if text:
                print(f"  Tag: {el.name}, Text: {text}")
else:
    print("Not found review subscores container")
