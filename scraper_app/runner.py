from datetime import datetime
from pathlib import Path

from scraper_app.helpers import fetch_with_scrapling, save_json
from scraper_app.models import ScrapingJob
from scraper_app.services.registry import SERVICES


def run_scraping_once(job: ScrapingJob, verbose: bool = False) -> int:
    service = SERVICES[job.service]
    html_path = Path(job.html)
    output_path = Path(job.output)

    if not job.skip_fetch:
        if verbose:
            print(
                f"[{datetime.now():%Y-%m-%d %H:%M:%S}] "
                f"Buscando {service.label} com Scrapling..."
            )
        fetch_with_scrapling(job.url, html_path, service.wait_selector)

    results = service.extractor(html_path)
    save_json(results, output_path)
    return len(results)
