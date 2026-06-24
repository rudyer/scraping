import json
from pathlib import Path

from scraper_app.models import ScrapingService


SERVICE_KEY = "mercado_livre"


def raw_decode_from(text: str, start: int):
    decoder = json.JSONDecoder()
    return decoder.raw_decode(text[start:])


def iter_results_arrays(text: str):
    marker = '"results"'
    cursor = 0

    while True:
        key_position = text.find(marker, cursor)
        if key_position == -1:
            break

        colon_position = text.find(":", key_position + len(marker))
        if colon_position == -1:
            break

        value_position = colon_position + 1
        while value_position < len(text) and text[value_position].isspace():
            value_position += 1

        if value_position < len(text) and text[value_position] == "[":
            try:
                value, consumed = raw_decode_from(text, value_position)
                if isinstance(value, list):
                    yield value
                cursor = value_position + consumed
                continue
            except json.JSONDecodeError:
                pass

        cursor = key_position + len(marker)


def find_first_key(value, key: str):
    if isinstance(value, dict):
        if key in value:
            return value[key]
        for child in value.values():
            found = find_first_key(child, key)
            if found is not None:
                return found
    elif isinstance(value, list):
        for child in value:
            found = find_first_key(child, key)
            if found is not None:
                return found

    return None


def score_results_array(value: list) -> tuple[int, int]:
    if not value:
        return (0, 0)

    dict_items = [item for item in value if isinstance(item, dict)]
    polycard_items = [
        item for item in dict_items if isinstance(item.get("polycard"), dict)
    ]
    priced_items = [
        item
        for item in polycard_items
        if find_first_key(item, "current_price") is not None
    ]

    return (len(polycard_items) * 1000 + len(priced_items) * 100, len(value))


def extract_results(html_path: Path) -> list:
    text = html_path.read_text(encoding="utf-8", errors="replace")
    candidates = list(iter_results_arrays(text))

    if not candidates:
        raise ValueError(f'Nenhum campo "results" encontrado em {html_path}')

    best = max(candidates, key=score_results_array)
    if score_results_array(best)[0] == 0:
        raise ValueError(
            'Campos "results" encontrados, mas nenhum parece ser a lista de produtos'
        )

    return best


mercado_livre_service = ScrapingService(
    key=SERVICE_KEY,
    label="Mercado Livre",
    wait_selector=".ui-search-layout__item",
    extractor=extract_results,
)
