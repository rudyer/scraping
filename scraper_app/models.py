from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class ScrapingService:
    key: str
    label: str
    wait_selector: str
    extractor: Callable[[Path], list]


@dataclass(frozen=True)
class ScrapingJob:
    service: str
    url: str
    html: str
    output: str
    skip_fetch: bool = False
