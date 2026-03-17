import argparse
import json
import logging
import time
from pathlib import Path
from typing import List

import config
from core.ai_summary import build_ai_summary
from core.diff_engine import build_diff_payload
from core.extractor import extract_monitoring_text
from core.fetcher import fetch_page
from core.models import SiteConfig
from core.notifier import send_telegram_message
from core.storage import load_snapshot, save_snapshot

BASE_DIR = Path(__file__).resolve().parent
SITES_FILE = BASE_DIR / "sites.json"
LOGS_DIR = BASE_DIR / "logs"

LOGS_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOGS_DIR / "monitor.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def load_sites() -> List[SiteConfig]:
    if not SITES_FILE.exists():
        raise FileNotFoundError(f"sites.json not found: {SITES_FILE}")

    raw_items = json.loads(SITES_FILE.read_text(encoding="utf-8"))
    sites = []

    for item in raw_items:
        if item.get("enabled", True):
            sites.append(
                SiteConfig.from_dict(item, config.DEFAULT_CHECK_INTERVAL_SECONDS)
            )

    return sites


def build_summary(previous_text: str, current_text: str, diff_payload: dict) -> str:
    if config.ENABLE_AI_SUMMARY and str(config.OPENAI_API_KEY).strip():
        try:
            summary = build_ai_summary(
                old_text=previous_text,
                new_text=current_text,
                diff_preview=diff_payload["diff_preview"],
                api_key=config.OPENAI_API_KEY,
                model=config.OPENAI_MODEL,
            )
            if summary.strip():
                return summary.strip()
        except Exception as exc:
            logger.warning("AI summary unavailable, using fallback: %s", exc)

    return diff_payload["fallback_summary"]


def process_site(site: SiteConfig) -> None:
    logger.info("Checking site: %s", site.name)

    html, final_url, status_code = fetch_page(
        url=site.url,
        timeout=config.REQUEST_TIMEOUT_SECONDS,
        user_agent=config.USER_AGENT,
    )

    current_text = extract_monitoring_text(html=html, selector=site.selector)

    current_snapshot = {
        "name": site.name,
        "url": final_url,
        "status_code": status_code,
        "text": current_text,
    }

    previous_snapshot = load_snapshot(site.name)

    if previous_snapshot is None:
        save_snapshot(site.name, current_snapshot)
        logger.info("Initial snapshot created for: %s", site.name)
        return

    diff_payload = build_diff_payload(
        old_text=previous_snapshot.get("text", ""),
        new_text=current_text,
        max_chars=config.MAX_DIFF_CHARS,
    )

    if not diff_payload["changed"]:
        logger.info("No changes detected: %s", site.name)
        return

    summary = build_summary(
        previous_text=previous_snapshot.get("text", ""),
        current_text=current_text,
        diff_payload=diff_payload,
    )

    message = (
        "CHANGE DETECTED\n\n"
        f"Site: {site.name}\n"
        f"URL: {final_url}\n"
        f"Status: {status_code}\n\n"
        f"Summary:\n{summary}"
    )

    sent = send_telegram_message(
        bot_token=config.TELEGRAM_BOT_TOKEN,
        chat_id=config.TELEGRAM_CHAT_ID,
        text=message,
    )

    if sent:
        logger.info("Telegram alert sent: %s", site.name)
        save_snapshot(site.name, current_snapshot)
        logger.info("Snapshot updated: %s", site.name)
    else:
        logger.warning(
            "Telegram alert failed, snapshot NOT updated to avoid losing event: %s",
            site.name,
        )


def run_once() -> None:
    sites = load_sites()
    if not sites:
        logger.warning("No enabled sites found in sites.json")
        return

    for site in sites:
        try:
            process_site(site)
        except Exception as exc:
            logger.exception("Failed to process site %s: %s", site.name, exc)


def run_forever() -> None:
    sites = load_sites()
    if not sites:
        logger.warning("No enabled sites found in sites.json")
        return

    last_run = {site.name: 0.0 for site in sites}

    while True:
        now = time.time()

        for site in sites:
            due = now - last_run[site.name] >= site.check_interval_seconds
            if not due:
                continue

            try:
                process_site(site)
            except Exception as exc:
                logger.exception("Failed to process site %s: %s", site.name, exc)
            finally:
                last_run[site.name] = time.time()

        time.sleep(3)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Website Monitoring Agent")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Check all enabled sites once and exit.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.once:
        run_once()
    else:
        run_forever()