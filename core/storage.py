import json
import re
from datetime import datetime, UTC
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
SNAPSHOT_DIR = BASE_DIR / "data" / "snapshots"
SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)


def safe_name(name: str) -> str:
    value = name.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_") or "site"


def snapshot_path(site_name: str) -> Path:
    return SNAPSHOT_DIR / f"{safe_name(site_name)}.json"


def load_snapshot(site_name: str) -> dict | None:
    path = snapshot_path(site_name)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_snapshot(site_name: str, snapshot: dict) -> None:
    payload = {
        **snapshot,
        "saved_at": datetime.now(UTC).isoformat(),
    }
    path = snapshot_path(site_name)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
