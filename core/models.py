from dataclasses import dataclass
from typing import Optional


@dataclass
class SiteConfig:
    name: str
    url: str
    selector: Optional[str]
    enabled: bool
    check_interval_seconds: int

    @classmethod
    def from_dict(cls, data: dict, default_interval_seconds: int) -> "SiteConfig":
        return cls(
            name=data["name"].strip(),
            url=data["url"].strip(),
            selector=(data.get("selector") or "body").strip(),
            enabled=bool(data.get("enabled", True)),
            check_interval_seconds=int(
                data.get("check_interval_seconds", default_interval_seconds)
            ),
        )
