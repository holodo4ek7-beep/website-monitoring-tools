import time
import requests
from bs4 import BeautifulSoup

TOKEN = "8384115479:AAGNikij3X1a8mixSO3lgG-YFgUWS93WmIA"
CHAT_ID = 301711737

URL = "https://books.toscrape.com/catalogue/category/books_1/index.html"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

CHECK_INTERVAL = 60


def current_time():
    return time.strftime("%H:%M:%S")


def send_telegram(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    try:
        response = requests.post(
            url,
            data={"chat_id": CHAT_ID, "text": message},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()

        if not result.get("ok"):
            print(current_time(), "Ошибка Telegram API:", result)

    except requests.RequestException as error:
        print(current_time(), "Ошибка отправки в Telegram:", error)


def get_listings():
    response = requests.get(URL, headers=HEADERS, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    books = soup.find_all("article", class_="product_pod")

    titles = []

    for book in books:
        title = book.h3.a["title"].strip()
        titles.append(title)

    return titles


def monitor():
    seen = set()

    try:
        first_listings = get_listings()
        seen.update(first_listings)
        print(current_time(), f"Базовая загрузка: найдено {len(first_listings)} карточек. Ожидание новых...")
    except Exception as error:
        print(current_time(), f"Ошибка стартовой загрузки: {error}")
        return

    while True:
        try:
            listings = get_listings()

            for title in listings:
                if title not in seen:
                    message = f"Новое объявление:\n{title}"
                    print(current_time(), message)
                    send_telegram(message)
                    seen.add(title)

            print(current_time(), f"Проверка завершена. Всего известно карточек: {len(seen)}")

        except Exception as error:
            print(current_time(), "Ошибка:", error)

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    monitor()