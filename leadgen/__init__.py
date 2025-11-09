"""
Lead Generator - Colectează lead-uri de pe listafirme.ro.

Acest pachet oferă funcționalitate pentru:
- Crawling pagini web cu respectarea robots.txt
- Scraping date companii (nume, email, website, oraș, telefon)
- Export date în CSV și JSON
- Interfață GUI
"""

__version__ = '1.0.0'
__author__ = 'Lead Generator Team'

from .crawler_listafirme import ListaFirmeCrawler
from .scraper_listafirme import ListaFirmeScraper
from .exporter import DataExporter
from .utils import (
    validate_email,
    extract_email,
    normalize_url,
    is_valid_url,
    RobotsChecker,
    setup_logger
)

__all__ = [
    'ListaFirmeCrawler',
    'ListaFirmeScraper',
    'DataExporter',
    'validate_email',
    'extract_email',
    'normalize_url',
    'is_valid_url',
    'RobotsChecker',
    'setup_logger'
]

