from scraper_app.models import ScrapingService
from scraper_app.services.mercado_livre import mercado_livre_service


SERVICES: dict[str, ScrapingService] = {
    mercado_livre_service.key: mercado_livre_service,
}
