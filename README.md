# AI Website Monitoring Agent

A production-oriented Python tool that monitors websites for content changes, summarizes updates, and sends alerts to Telegram.

## What it does

This project helps businesses track important website changes automatically.

It can be used for:

- competitor website monitoring
- price change detection
- product page tracking
- landing page monitoring
- content change alerts

## Features

- monitor one or multiple websites
- detect text changes on a full page or inside a CSS selector
- save previous snapshots locally
- compare old vs new page content
- send Telegram alerts when changes are detected
- optional AI-generated change summary
- fallback summary if AI is unavailable
- safe snapshot update logic to avoid losing events
- logging to file and console

## Example alert

CHANGE DETECTED

Site: Python  
URL: https://www.python.org/  
Status: 200  

Summary:  
Content changed on the monitored page.  
Detected differences between the previous and current version.

## Project structure

```text
ai_website_monitoring_agent/
├── main.py
├── config.py
├── config.example.py
├── requirements.txt
├── sites.json
├── README.md
├── .gitignore
├── core/
│   ├── ai_summary.py
│   ├── diff_engine.py
│   ├── extractor.py
│   ├── fetcher.py
│   ├── models.py
│   ├── notifier.py
│   └── storage.py
├── data/
│   └── snapshots/
└── logs/
```

## Requirements

- Python 3.11+
- Telegram bot token
- Telegram chat id
- OpenAI API key (optional)

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create a local `config.py` based on `config.example.py`.

Example:

```python
OPENAI_API_KEY = ""
OPENAI_MODEL = "gpt-5-mini"

TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"

DEFAULT_CHECK_INTERVAL_SECONDS = 300
REQUEST_TIMEOUT_SECONDS = 20
ENABLE_AI_SUMMARY = False
MAX_DIFF_CHARS = 5000

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/132.0.0.0 Safari/537.36"
)
```

## Site configuration

Edit `sites.json`.

Example:

```json
[
  {
    "name": "Python",
    "url": "https://www.python.org/",
    "selector": "body",
    "enabled": true,
    "check_interval_seconds": 300
  }
]
```

## How it works

1. The script loads enabled websites from `sites.json`
2. It downloads the page content
3. It extracts text from the full page or a CSS selector
4. It compares the current version with the previous snapshot
5. If changes are detected, it builds a summary
6. It sends a Telegram alert
7. It updates the snapshot only after a successful alert

## Run once

```bash
python main.py --once
```

## Run continuously

```bash
python main.py
```

## Notes

- On the first run, the script creates an initial snapshot
- On the next run, it compares the new page content with the saved snapshot
- If AI summary is disabled or unavailable, the script uses a fallback text summary
- If Telegram sending fails, the snapshot is not updated, so the event is not lost

## Use cases

- e-commerce competitor monitoring
- price tracking
- stock / availability monitoring
- website content change alerts
- landing page update monitoring

## Limitations of v1

- static HTML monitoring only
- no JavaScript rendering yet
- local snapshot storage only
- Telegram is the only notification channel in v1

## Roadmap

- JavaScript-rendered page support
- email alerts
- webhook alerts
- dashboard / admin panel
- database storage
- Docker deployment
- multi-user support

## Security

Do not upload your real `config.py` to GitHub.  
Use `config.example.py` as a public template.

## License

Private / commercial use by project owner.
