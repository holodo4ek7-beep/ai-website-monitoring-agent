from difflib import unified_diff
from hashlib import sha256


def build_diff_payload(old_text: str, new_text: str, max_chars: int = 5000) -> dict:
    old_hash = sha256(old_text.encode("utf-8")).hexdigest()
    new_hash = sha256(new_text.encode("utf-8")).hexdigest()

    if old_hash == new_hash:
        return {
            "changed": False,
            "diff_preview": "",
            "fallback_summary": "No text changes detected.",
        }

    diff_lines = list(
        unified_diff(
            old_text.split(),
            new_text.split(),
            fromfile="previous",
            tofile="current",
            lineterm="",
            n=1,
        )
    )
    diff_preview = "\n".join(diff_lines)[:max_chars]

    fallback_summary = (
        "Website text changed. "
        "AI summary is disabled or unavailable. "
        "Review the latest snapshot for exact details."
    )

    return {
        "changed": True,
        "diff_preview": diff_preview,
        "fallback_summary": fallback_summary,
    }
