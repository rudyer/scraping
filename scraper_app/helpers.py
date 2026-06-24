import json
from pathlib import Path


def response_to_html(response) -> str:
    for attr_name in ("html_content", "html", "body", "content", "text"):
        value = getattr(response, attr_name, None)
        if value is None:
            continue

        if callable(value):
            value = value()

        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")

        if isinstance(value, str) and value:
            return value

    return str(response)


def fetch_with_scrapling(url: str, html_path: Path, wait_selector: str) -> None:
    try:
        from scrapling.fetchers import StealthyFetcher
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            'Scrapling nao esta instalado. Instale com: pip install "scrapling[fetchers]" '
            "e depois rode: scrapling install"
        ) from exc

    html_path.parent.mkdir(parents=True, exist_ok=True)
    page = StealthyFetcher.fetch(
        url,
        headless=True,
        network_idle=True,
        wait=5000,
        wait_selector=wait_selector,
        timeout=60000,
    )
    html_path.write_text(response_to_html(page), encoding="utf-8")


def save_json(data, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
