import requests
from flask import Flask, request, jsonify

app = Flask(__name__)


def header(name, default=None):
    value = request.headers.get(name)
    if value is None or value == "":
        return default
    return value.strip()


def header_bool(name, default=False):
    value = header(name)
    if value is None:
        return default
    return value.lower() in ["1", "true", "yes", "y", "on"]


def build_proxies(proxy_url):
    if not proxy_url:
        return None

    return {
        "http": proxy_url,
        "https": proxy_url,
    }


def split_telegram_message(text, limit=3900):
    if len(text) <= limit:
        return [text]

    chunks = []
    current = ""

    for line in text.splitlines(keepends=True):
        if len(current) + len(line) <= limit:
            current += line
        else:
            if current:
                chunks.append(current)
            current = line

    if current:
        chunks.append(current)

    return chunks


def send_telegram(
    bot_token,
    chat_id,
    text,
    proxy_url=None,
    parse_mode=None,
    message_thread_id=None,
    disable_notifications=False,
    disable_web_page_preview=True,
    protect_content=False,
):
    telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    proxies = build_proxies(proxy_url)

    results = []

    for chunk in split_telegram_message(text):
        payload = {
            "chat_id": chat_id,
            "text": chunk,
            "disable_notification": disable_notifications,
            "disable_web_page_preview": disable_web_page_preview,
            "protect_content": protect_content,
        }

        if parse_mode:
            payload["parse_mode"] = parse_mode

        if message_thread_id:
            payload["message_thread_id"] = message_thread_id

        response = requests.post(
            telegram_url,
            json=payload,
            proxies=proxies,
            timeout=20,
        )

        results.append({
            "status_code": response.status_code,
            "response": response.text,
        })

        if not response.ok:
            return False, results

    return True, results


@app.route("/telegram", methods=["POST"])
def telegram():
    bot_token = header("X-Telegram-Bot-Token")
    chat_id = header("X-Telegram-Chat-Id")

    if not bot_token:
        return jsonify({
            "ok": False,
            "error": "missing header X-Telegram-Bot-Token",
        }), 400

    if not chat_id:
        return jsonify({
            "ok": False,
            "error": "missing header X-Telegram-Chat-Id",
        }), 400

    proxy_url = header("X-Telegram-Proxy-Url")
    parse_mode = header("X-Telegram-Parse-Mode")
    message_thread_id = header("X-Telegram-Message-Thread-Id")

    disable_notifications = header_bool("X-Telegram-Disable-Notifications", False)
    disable_web_page_preview = header_bool("X-Telegram-Disable-Web-Page-Preview", True)
    protect_content = header_bool("X-Telegram-Protect-Content", False)

    data = request.get_json(force=True, silent=True) or {}

    text = data.get("text") or data.get("message")

    if not text:
        return jsonify({
            "ok": False,
            "error": "missing text/message in request body",
        }), 400

    ok, results = send_telegram(
        bot_token=bot_token,
        chat_id=chat_id,
        text=str(text),
        proxy_url=proxy_url,
        parse_mode=parse_mode,
        message_thread_id=message_thread_id,
        disable_notifications=disable_notifications,
        disable_web_page_preview=disable_web_page_preview,
        protect_content=protect_content,
    )

    if not ok:
        return jsonify({
            "ok": False,
            "telegram_results": results,
        }), 500

    return jsonify({
        "ok": True,
        "sent_parts": len(results),
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000)
