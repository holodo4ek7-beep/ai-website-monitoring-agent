import requests


def send_telegram_message(bot_token, chat_id, text: str) -> bool:
    bot_token = str(bot_token).strip() if bot_token is not None else ""
    chat_id = str(chat_id).strip() if chat_id is not None else ""

    if not bot_token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text[:4096],
        "disable_web_page_preview": True,
    }

    try:
        response = requests.post(url, json=payload, timeout=20)
        response.raise_for_status()
        data = response.json()
        return bool(data.get("ok"))
    except Exception:
        return False