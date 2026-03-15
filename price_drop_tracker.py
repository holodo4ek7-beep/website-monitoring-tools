import time
import requests
from bs4 import BeautifulSoup

TOKEN = "8384115479:AAGNikij3X1a8mixSO3lgG-YFgUWS93WmIA"
CHAT_ID = 301711737

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

CHECK_INTERVAL = 60

targets = [
    {
        "name": "Book 1",
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
        "tag": "p",
        "class": "price_color",
        "target_price": 50.00
    },
    {
        "name": "Book 2",
        "url": "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html",
        "tag": "p",
        "class": "price_color",
        "target_price": 50.00
    }
]


def current_time():
    return time.strftime("%H:%M:%S")


def send_telegram(message):
    telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    try:
        response = requests.post(
            telegram_url,
            data={"chat_id": CHAT_ID, "text": message},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()

        if not result.get("ok"):
            print(current_time(), "Ошибка Telegram API:", result)

    except requests.RequestException as error:
        print(current_time(), "Ошибка отправки в Telegram:", error)


def extract_number(text):
    cleaned = ''.join(char for char in text if char.isdigit() or char == '.')
    if not cleaned:
        raise ValueError(f"Не удалось извлечь число из строки: {text}")
    return float(cleaned)


def get_price(target):
    response = requests.get(target["url"], headers=HEADERS, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    element = soup.find(target["tag"], class_=target["class"])

    if element is None:
        raise ValueError(
            f'Элемент не найден: tag={target["tag"]}, class={target["class"]}'
        )

    return extract_number(element.text.strip())


def monitor_prices():
    last_prices = {}
    alerted_targets = set()

    while True:
        for target in targets:
            name = target["name"]

            try:
                current_price = get_price(target)
                target_price = target["target_price"]

                if name not in last_prices:
                    last_prices[name] = current_price
                    print(current_time(), f"{name} стартовая цена: {current_price}")

                else:
                    old_price = last_prices[name]

                    if current_price < old_price:
                        print(
                            current_time(),
                            f"{name} цена упала: {old_price} -> {current_price}"
                        )
                    else:
                        print(
                            current_time(),
                            f"{name} без снижения: {current_price}"
                        )

                    last_prices[name] = current_price

                if current_price <= target_price and name not in alerted_targets:
                    message = (
                        f"Цена достигла цели\n\n"
                        f"{name}\n"
                        f"Текущая цена: {current_price}\n"
                        f"Целевая цена: {target_price}\n"
                        f"Ссылка: {target['url']}"
                    )

                    print(current_time(), message)
                    send_telegram(message)
                    alerted_targets.add(name)

            except Exception as error:
                print(current_time(), f"Ошибка в {name}: {error}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    monitor_prices()