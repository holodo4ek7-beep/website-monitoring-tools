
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
        "name": "Book price 1",
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
        "tag": "p",
        "class": "price_color"
    },
    {
        "name": "Book price 2",
        "url": "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html",
        "tag": "p",
        "class": "price_color"
    }
]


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


def current_time():
    return time.strftime("%H:%M:%S")


def extract_number(text):
    cleaned = ''.join(char for char in text if char.isdigit() or char == '.')
    if not cleaned:
        raise ValueError(f"Не удалось извлечь число из строки: {text}")
    return float(cleaned)


def get_target_value(target):
    response = requests.get(target["url"], headers=HEADERS, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    element = soup.find(target["tag"], class_=target["class"])

    if element is None:
        raise ValueError(
            f'Элемент не найден: tag={target["tag"]}, class={target["class"]}'
        )

    text = element.text.strip()
    value = extract_number(text)
    return value


def monitor_targets():
    last_values = {}

    while True:
        for target in targets:
            name = target["name"]

            try:
                value = get_target_value(target)

                if name not in last_values:
                    last_values[name] = value
                    print(current_time(), f"{name} первая цена: {value}")

                else:
                    old_value = last_values[name]

                    if value != old_value:
                        change = value - old_value

                        message = (
                            f"{name} изменился\n\n"
                            f"Было: {old_value}\n"
                            f"Стало: {value}\n"
                            f"Изменение: {change}"
                        )

                        print(current_time(), message)
                        send_telegram(message)
                        last_values[name] = value

                    else:
                        print(current_time(), f"{name} без изменений: {value}")

            except Exception as error:
                print(current_time(), f"Ошибка в {name}: {error}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    monitor_targets()