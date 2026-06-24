import time
from datetime import datetime

from scraper_app.config import (
    DEFAULT_DURATION_SECONDS,
    DEFAULT_HTML,
    DEFAULT_INTERVAL_SECONDS,
    DEFAULT_OUTPUT,
    DEFAULT_URL,
)
from scraper_app.models import ScrapingJob
from scraper_app.runner import run_scraping_once
from scraper_app.services.registry import SERVICES


def run_tui() -> None:
    try:
        from textual.app import App, ComposeResult
        from textual.containers import Horizontal, Vertical
        from textual.widgets import Button, Footer, Header, Input, Label, RichLog, Select
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Textual nao esta instalado. Instale com: pip install textual"
        ) from exc

    class ScrapingTui(App):
        CSS = """
        Screen {
            align: center middle;
        }

        #panel {
            width: 86;
            max-width: 95%;
            height: auto;
            border: solid $primary;
            padding: 1 2;
        }

        .field-label {
            margin-top: 1;
        }

        #actions {
            margin-top: 1;
            height: auto;
        }

        Button {
            margin-right: 1;
        }

        #log {
            height: 8;
            margin-top: 1;
            border: round $surface;
        }
        """

        BINDINGS = [
            ("ctrl+r", "run_scraping", "Executar"),
            ("ctrl+q", "quit", "Sair"),
        ]

        def compose(self) -> ComposeResult:
            options = [(service.label, service.key) for service in SERVICES.values()]
            yield Header(show_clock=True)
            with Vertical(id="panel"):
                yield Label("Servico", classes="field-label")
                yield Select(
                    options,
                    value="mercado_livre",
                    allow_blank=False,
                    id="service",
                )
                yield Label("URL", classes="field-label")
                yield Input(DEFAULT_URL, id="url")
                yield Label("HTML salvo", classes="field-label")
                yield Input(DEFAULT_HTML, id="html")
                yield Label("JSON de saida", classes="field-label")
                yield Input(DEFAULT_OUTPUT, id="output")
                yield Label("Intervalo entre requisicoes (segundos)", classes="field-label")
                yield Input(str(DEFAULT_INTERVAL_SECONDS), id="interval")
                yield Label("Tempo total automatico (segundos)", classes="field-label")
                yield Input(str(DEFAULT_DURATION_SECONDS), id="duration")
                with Horizontal(id="actions"):
                    yield Button("Executar", variant="primary", id="run")
                    yield Button("Automatico", variant="success", id="auto")
                    yield Button("Usar HTML local", id="skip")
                    yield Button("Sair", id="quit")
                yield RichLog(id="log", highlight=True, markup=True)
            yield Footer()

        def on_mount(self) -> None:
            self.log_message("Pronto. Preencha a URL e execute.")

        def log_message(self, message: str) -> None:
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.query_one("#log", RichLog).write(f"[{timestamp}] {message}")

        def on_button_pressed(self, event: Button.Pressed) -> None:
            if event.button.id == "quit":
                self.exit()
            elif event.button.id == "run":
                self.start_scraping(skip_fetch=False, automatic=False)
            elif event.button.id == "auto":
                self.start_scraping(skip_fetch=False, automatic=True)
            elif event.button.id == "skip":
                self.start_scraping(skip_fetch=True, automatic=False)

        def action_run_scraping(self) -> None:
            self.start_scraping(skip_fetch=False, automatic=False)

        def start_scraping(self, skip_fetch: bool, automatic: bool) -> None:
            service = self.query_one("#service", Select).value
            url = self.query_one("#url", Input).value.strip()
            html = self.query_one("#html", Input).value.strip()
            output = self.query_one("#output", Input).value.strip()
            interval_text = self.query_one("#interval", Input).value.strip()
            duration_text = self.query_one("#duration", Input).value.strip()

            if not url:
                self.log_message("[red]Informe uma URL.[/red]")
                return
            if not html:
                self.log_message("[red]Informe o caminho do HTML.[/red]")
                return
            if not output:
                self.log_message("[red]Informe o caminho do JSON de saida.[/red]")
                return
            try:
                interval = int(interval_text)
                duration = int(duration_text)
            except ValueError:
                self.log_message("[red]Intervalo e tempo total devem ser numeros inteiros.[/red]")
                return
            if interval <= 0:
                self.log_message("[red]O intervalo deve ser maior que zero.[/red]")
                return
            if duration < 0:
                self.log_message("[red]O tempo total nao pode ser negativo.[/red]")
                return
            if automatic and duration == 0:
                self.log_message("[red]Informe um tempo total maior que zero para o automatico.[/red]")
                return

            self.set_action_buttons(disabled=True)
            mode = "HTML local" if skip_fetch else SERVICES[service].label
            if automatic:
                mode = f"Automatico: {mode}, intervalo {interval}s, total {duration}s"
            self.log_message(f"Iniciando: {mode}")
            job = ScrapingJob(
                service=service,
                url=url,
                html=html,
                output=output,
                skip_fetch=skip_fetch,
            )
            self.run_worker(
                lambda: self.scrape_in_worker(job, automatic, interval, duration),
                thread=True,
                exclusive=True,
            )

        def scrape_in_worker(
            self,
            job: ScrapingJob,
            automatic: bool,
            interval: int,
            duration: int,
        ) -> None:
            if automatic:
                self.scrape_automatically(job, interval, duration)
                return

            try:
                count = run_scraping_once(job)
            except Exception as exc:
                self.call_from_thread(
                    self.finish_scraping,
                    False,
                    f"Erro: {exc}",
                )
                return

            self.call_from_thread(
                self.finish_scraping,
                True,
                f"{count} itens salvos em {job.output}",
            )

        def scrape_automatically(
            self,
            job: ScrapingJob,
            interval: int,
            duration: int,
        ) -> None:
            started_at = time.monotonic()
            run_number = 0

            while True:
                run_number += 1
                self.call_from_thread(
                    self.log_message,
                    f"Rodada {run_number}: buscando dados...",
                )

                try:
                    count = run_scraping_once(job)
                except Exception as exc:
                    self.call_from_thread(
                        self.finish_scraping,
                        False,
                        f"Erro na rodada {run_number}: {exc}",
                    )
                    return

                self.call_from_thread(
                    self.log_message,
                    f"[green]Rodada {run_number}: {count} itens salvos em {job.output}[/green]",
                )

                elapsed = time.monotonic() - started_at
                if elapsed >= duration:
                    break

                wait_seconds = min(interval, max(0, duration - elapsed))
                if wait_seconds <= 0:
                    break

                self.call_from_thread(
                    self.log_message,
                    f"Aguardando {wait_seconds:.0f}s para a proxima rodada...",
                )
                time.sleep(wait_seconds)

            self.call_from_thread(
                self.finish_scraping,
                True,
                f"Automatico finalizado apos {run_number} rodada(s).",
            )

        def finish_scraping(self, ok: bool, message: str) -> None:
            self.set_action_buttons(disabled=False)
            color = "green" if ok else "red"
            self.log_message(f"[{color}]{message}[/{color}]")

        def set_action_buttons(self, disabled: bool) -> None:
            self.query_one("#run", Button).disabled = disabled
            self.query_one("#auto", Button).disabled = disabled
            self.query_one("#skip", Button).disabled = disabled

    ScrapingTui().run()
