import argparse
import sys
import time
from datetime import datetime

from scraper_app.config import (
    DEFAULT_DURATION_SECONDS,
    DEFAULT_HTML,
    DEFAULT_INTERVAL_SECONDS,
    DEFAULT_OUTPUT,
)
from scraper_app.models import ScrapingJob
from scraper_app.runner import run_scraping_once
from scraper_app.services.registry import SERVICES
from scraper_app.ui import run_tui


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Busca e extrai resultados de servicos suportados."
    )
    parser.add_argument("--service", choices=SERVICES.keys())
    parser.add_argument("--url")
    parser.add_argument("--html", default=DEFAULT_HTML)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--interval", type=int, default=DEFAULT_INTERVAL_SECONDS)
    parser.add_argument(
        "--duration",
        type=int,
        default=DEFAULT_DURATION_SECONDS,
        help=(
            "Tempo total em segundos para repetir a busca. "
            "Use 0 para repetir indefinidamente quando --watch estiver ativo."
        ),
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Executa uma vez e encerra. Esse ja e o comportamento padrao.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Repete a busca respeitando o intervalo configurado.",
    )
    parser.add_argument(
        "--skip-fetch",
        action="store_true",
        help="Nao busca a URL; usa o HTML ja existente.",
    )
    return parser


def run_once(args) -> None:
    job = ScrapingJob(
        service=args.service,
        url=args.url,
        html=args.html,
        output=args.output,
        skip_fetch=args.skip_fetch,
    )
    count = run_scraping_once(job, verbose=True)
    print(
        f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {count} itens salvos em {args.output}"
    )


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.service is None or args.url is None:
        run_tui()
        return

    if args.interval <= 0:
        parser.error("--interval deve ser maior que zero.")
    if args.duration < 0:
        parser.error("--duration nao pode ser negativo.")

    had_error = False
    started_at = time.monotonic()
    should_repeat = args.watch or args.duration > 0

    while True:
        try:
            run_once(args)
        except Exception as exc:
            had_error = True
            print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Erro: {exc}")

        elapsed = time.monotonic() - started_at
        if args.once or not should_repeat:
            break
        if args.duration > 0 and elapsed >= args.duration:
            break

        wait_seconds = args.interval
        if args.duration > 0:
            wait_seconds = min(wait_seconds, max(0, args.duration - elapsed))
            if wait_seconds <= 0:
                break

        print(f"Aguardando {wait_seconds:.0f} segundos...")
        time.sleep(wait_seconds)

    if had_error:
        sys.exit(1)


if __name__ == "__main__":
    main()
