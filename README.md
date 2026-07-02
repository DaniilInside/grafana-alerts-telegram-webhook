# Grafana Telegram Webhook

<p align="right">
  <a href="#english">English</a> | <a href="#русский">Русский</a>
</p>

---

# English

## Grafana Telegram Webhook

A simple HTTP relay for Grafana Alerts that fully emulates the Grafana Telegram Contact Point while allowing messages to be sent through an HTTP/HTTPS proxy.

The main idea is simple: Grafana sends alerts to a Webhook Contact Point, and the relay forwards the message to the Telegram Bot API using parameters provided via HTTP headers.

## Features

- Fully compatible with the Grafana Telegram Contact Point
- HTTP and HTTPS proxy support
- All Telegram parameters are passed through HTTP headers
- Supports `parse_mode`
- Supports `message_thread_id` (Telegram Topics)
- Supports disabling notifications
- Supports disabling link previews
- Supports Protect Content
- Automatically splits long messages into multiple parts (Telegram message size limit)

---

## API

### POST `/telegram`

Receives an alert payload from Grafana and forwards the message to Telegram.

### Headers

| Header | Required | Description |
|---------|----------|-------------|
| `X-Telegram-Bot-Token` | ✅ | Telegram Bot Token |
| `X-Telegram-Chat-Id` | ✅ | Telegram Chat ID |
| `X-Telegram-Proxy-Url` | ❌ | HTTP/HTTPS Proxy URL |
| `X-Telegram-Parse-Mode` | ❌ | `Markdown`, `MarkdownV2`, `HTML` |
| `X-Telegram-Message-Thread-Id` | ❌ | Telegram Forum Topic ID |
| `X-Telegram-Disable-Notifications` | ❌ | `true/false` |
| `X-Telegram-Disable-Web-Page-Preview` | ❌ | `true/false` (default: `true`) |
| `X-Telegram-Protect-Content` | ❌ | `true/false` |

The following values are accepted for boolean fields:

- `true`
- `false`
- `1`
- `0`
- `yes`
- `no`
- `on`
- `off`

---

## Request Body

The relay does **not** format messages.

It expects Grafana to provide the final message text and simply forwards it to Telegram.

Supported payloads:

```json
{
  "text": "Alert text"
}
```

or

```json
{
  "message": "Alert text"
}
```

If both fields are present, `text` takes precedence.

---

## Example Request

```http
POST /telegram

X-Telegram-Bot-Token: 123456:ABC...
X-Telegram-Chat-Id: -1001234567890
X-Telegram-Proxy-Url: http://proxy:3128
X-Telegram-Parse-Mode: HTML
X-Telegram-Disable-Notifications: true
```

```json
{
  "text": "<b>Alert!</b>\nCPU usage > 90%"
}
```

---

## Health Check

```
GET /health
```

Response:

```json
{
  "ok": true
}
```

---

## Grafana Configuration

Create a **Webhook Contact Point** and set the relay URL:

```
http://relay:9000/telegram
```

Under **Optional Webhook settings → Extra Headers**, add the required headers:

| Header | Value |
|---------|-------|
| X-Telegram-Bot-Token | Bot Token |
| X-Telegram-Chat-Id | Chat ID |
| X-Telegram-Proxy-Url | Proxy URL (optional) |
| X-Telegram-Parse-Mode | HTML |

---

## Proxy

If the

```
X-Telegram-Proxy-Url
```

header is not specified, messages are sent directly to Telegram.

If specified, it is used for both HTTP and HTTPS connections.

Examples:

```
http://user:password@proxy.example.com:3128
```

or

```
socks5://user:password@proxy.example.com:1080
```

(if SOCKS support is available in the installed `requests` library).

---

## Telegram Message Limit

Telegram limits the maximum length of a single message.

The relay automatically splits long messages into chunks of approximately 3900 characters while preserving line breaks.

---

## Running

Install dependencies:

```bash
pip install flask requests
```

Run:

```bash
python app.py
```

By default, the service listens on:

```
0.0.0.0:9000
```

---

## API Responses

### Success

```json
{
  "ok": true,
  "sent_parts": 1
}
```

### Error

```json
{
  "ok": false,
  "telegram_results": [
    {
      "status_code": 400,
      "response": "..."
    }
  ]
}
```

or

```json
{
  "ok": false,
  "error": "missing header X-Telegram-Bot-Token"
}
```

---

# Русский

<a id="русский"></a>

## Grafana Telegram Webhook

Простой HTTP relay для Grafana Alerts, который полностью имитирует Telegram Contact Point, но позволяет использовать HTTP/HTTPS прокси при отправке сообщений.

Основная идея — Grafana вызывает webhook, настроенный как Contact Point, а relay пересылает сообщение в Telegram через Bot API, используя параметры, переданные в HTTP-заголовках.

## Возможности

- Полная совместимость с Telegram Contact Point Grafana
- Поддержка HTTP и HTTPS прокси
- Все параметры Telegram передаются через HTTP Headers
- Поддержка `parse_mode`
- Поддержка `message_thread_id` (Telegram Topics)
- Поддержка отключения уведомлений
- Поддержка отключения предпросмотра ссылок
- Поддержка Protect Content
- Автоматическое разбиение длинных сообщений на несколько частей (ограничение Telegram)

---

## API

### POST `/telegram`

Получает содержимое Alert от Grafana и пересылает сообщение в Telegram.

### Headers

| Header | Обязательный | Описание |
|---------|--------------|----------|
| `X-Telegram-Bot-Token` | ✅ | Токен Telegram Bot |
| `X-Telegram-Chat-Id` | ✅ | ID чата |
| `X-Telegram-Proxy-Url` | ❌ | HTTP/HTTPS Proxy URL |
| `X-Telegram-Parse-Mode` | ❌ | `Markdown`, `MarkdownV2`, `HTML` |
| `X-Telegram-Message-Thread-Id` | ❌ | Topic ID для Telegram Forum |
| `X-Telegram-Disable-Notifications` | ❌ | `true/false` |
| `X-Telegram-Disable-Web-Page-Preview` | ❌ | `true/false` (по умолчанию `true`) |
| `X-Telegram-Protect-Content` | ❌ | `true/false` |

Поддерживаются следующие значения для boolean-полей:

- `true`
- `false`
- `1`
- `0`
- `yes`
- `no`
- `on`
- `off`

---

## Request Body

Relay не форматирует сообщения.

Он ожидает уже готовый текст от Grafana и просто отправляет его в Telegram.

Поддерживаются поля:

```json
{
  "text": "Alert text"
}
```

или

```json
{
  "message": "Alert text"
}
```

Приоритет имеет поле `text`.

---

## Пример запроса

```http
POST /telegram

X-Telegram-Bot-Token: 123456:ABC...
X-Telegram-Chat-Id: -1001234567890
X-Telegram-Proxy-Url: http://proxy:3128
X-Telegram-Parse-Mode: HTML
X-Telegram-Disable-Notifications: true
```

```json
{
  "text": "<b>Alert!</b>\nCPU usage > 90%"
}
```

---

## Health Check

```
GET /health
```

Ответ:

```json
{
  "ok": true
}
```

---

## Настройка Grafana

Создайте **Webhook Contact Point** и укажите URL вашего relay:

```
http://relay:9000/telegram
```

В разделе **Optional Webhook settings → Extra Headers** добавьте необходимые параметры:

| Header | Value |
|---------|-------|
| X-Telegram-Bot-Token | Bot Token |
| X-Telegram-Chat-Id | Chat ID |
| X-Telegram-Proxy-Url | Proxy URL (если требуется) |
| X-Telegram-Parse-Mode | HTML |

---

## Прокси

Если заголовок

```
X-Telegram-Proxy-Url
```

не указан, сообщения отправляются напрямую в Telegram.

Если указан, он используется одновременно для HTTP и HTTPS соединений.

Пример:

```
http://user:password@proxy.example.com:3128
```

или

```
socks5://user:password@proxy.example.com:1080
```

(при наличии поддержки SOCKS в установленной библиотеке `requests`).

---

## Ограничение Telegram

Telegram ограничивает длину одного сообщения.

Relay автоматически разбивает длинные сообщения примерно по 3900 символов, сохраняя переносы строк.

---

## Запуск

Установка зависимостей:

```bash
pip install flask requests
```

Запуск:

```bash
python app.py
```

По умолчанию сервис слушает:

```
0.0.0.0:9000
```

---

## Ответы API

### Успех

```json
{
  "ok": true,
  "sent_parts": 1
}
```

### Ошибка

```json
{
  "ok": false,
  "telegram_results": [
    {
      "status_code": 400,
      "response": "..."
    }
  ]
}
```

или

```json
{
  "ok": false,
  "error": "missing header X-Telegram-Bot-Token"
}
```
