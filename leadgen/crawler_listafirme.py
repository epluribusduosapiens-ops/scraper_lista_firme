"""
Crawler automat pentru listafirme.ro - gaseste si proceseaza automat companii.
"""

import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Optional, List, Dict
from urllib.parse import urljoin, urlparse, parse_qs
import re
import json
import os
from datetime import datetime

from .utils import setup_logger
from .scraper_listafirme import ListaFirmeScraper


class ListaFirmeCrawler:
    """
    Crawler automat pentru listafirme.ro.
    Gaseste automat pagini de listare si extrage companii.
    """
    
    # URL-uri de start pentru diferite categorii
    START_URLS = [
        # Toate firmele - pagini generale
        "https://www.listafirme.ro/firme-active/",
        "https://www.listafirme.ro/firme-noi/",
        
        # TOATE JUDETELE ROMANIEI (alfabetic)
        "https://www.listafirme.ro/alba/",
        "https://www.listafirme.ro/arad/",
        "https://www.listafirme.ro/arges/",
        "https://www.listafirme.ro/bacau/",
        "https://www.listafirme.ro/bihor/",
        "https://www.listafirme.ro/bistrita-nasaud/",
        "https://www.listafirme.ro/botosani/",
        "https://www.listafirme.ro/brasov/",
        "https://www.listafirme.ro/braila/",
        "https://www.listafirme.ro/bucuresti/",
        "https://www.listafirme.ro/buzau/",
        "https://www.listafirme.ro/caras-severin/",
        "https://www.listafirme.ro/calarasi/",
        "https://www.listafirme.ro/cluj/",
        "https://www.listafirme.ro/constanta/",
        "https://www.listafirme.ro/covasna/",
        "https://www.listafirme.ro/dambovita/",
        "https://www.listafirme.ro/dolj/",
        "https://www.listafirme.ro/galati/",
        "https://www.listafirme.ro/giurgiu/",
        "https://www.listafirme.ro/gorj/",
        "https://www.listafirme.ro/harghita/",
        "https://www.listafirme.ro/hunedoara/",
        "https://www.listafirme.ro/ialomita/",
        "https://www.listafirme.ro/iasi/",
        "https://www.listafirme.ro/ilfov/",
        "https://www.listafirme.ro/maramures/",
        "https://www.listafirme.ro/mehedinti/",
        "https://www.listafirme.ro/mures/",
        "https://www.listafirme.ro/neamt/",
        "https://www.listafirme.ro/olt/",
        "https://www.listafirme.ro/prahova/",
        "https://www.listafirme.ro/satu-mare/",
        "https://www.listafirme.ro/salaj/",
        "https://www.listafirme.ro/sibiu/",
        "https://www.listafirme.ro/suceava/",
        "https://www.listafirme.ro/teleorman/",
        "https://www.listafirme.ro/timis/",
        "https://www.listafirme.ro/tulcea/",
        "https://www.listafirme.ro/vaslui/",
        "https://www.listafirme.ro/valcea/",
        "https://www.listafirme.ro/vrancea/",
        
        # CODURI CAEN POPULARE
        # IT & Technology
        "https://www.listafirme.ro/caen/6201/",  # Activitati de realizare a soft-ului la comanda
        "https://www.listafirme.ro/caen/6202/",  # Activitati de consultanta in tehnologia informatiei
        "https://www.listafirme.ro/caen/6203/",  # Activitati de management (gestiune si exploatare) a mijloacelor de calcul
        "https://www.listafirme.ro/caen/6209/",  # Alte activitati de servicii privind tehnologia informatiei
        "https://www.listafirme.ro/caen/6311/",  # Prelucrarea datelor, administrarea paginilor web si activitati conexe
        "https://www.listafirme.ro/caen/6312/",  # Activitati ale portalurilor web
        
        # Constructii
        "https://www.listafirme.ro/caen/4120/",  # Lucrari de constructii a cladirilor rezidentiale si nerezidentiale
        "https://www.listafirme.ro/caen/4110/",  # Dezvoltare (promovare) imobiliara
        "https://www.listafirme.ro/caen/4311/",  # Lucrari de demolare a constructiilor
        "https://www.listafirme.ro/caen/4312/",  # Lucrari de pregatire a terenului
        "https://www.listafirme.ro/caen/4321/",  # Lucrari de instalatii electrice
        "https://www.listafirme.ro/caen/4322/",  # Lucrari de instalatii sanitare, de incalzire si de aer conditionat
        "https://www.listafirme.ro/caen/4329/",  # Alte lucrari de instalatii pentru constructii
        "https://www.listafirme.ro/caen/4331/",  # Lucrari de ipsoserie
        "https://www.listafirme.ro/caen/4332/",  # Lucrari de tamplarie si dulgherie
        "https://www.listafirme.ro/caen/4333/",  # Lucrari de pardosire si placare a peretilor
        "https://www.listafirme.ro/caen/4334/",  # Lucrari de vopsitorie, zugraveli si montari de geamuri
        "https://www.listafirme.ro/caen/4339/",  # Alte lucrari de finisare
        "https://www.listafirme.ro/caen/4391/",  # Lucrari de invelitori, sarpante si terase la constructii
        "https://www.listafirme.ro/caen/4399/",  # Alte lucrari speciale de constructii
        
        # Comert
        "https://www.listafirme.ro/caen/4711/",  # Comert cu amanuntul in magazine nespecializate, cu vanzare predominanta de produse alimentare, bauturi si tutun
        "https://www.listafirme.ro/caen/4719/",  # Comert cu amanuntul in magazine nespecializate, cu vanzare predominanta de produse nealimentare
        "https://www.listafirme.ro/caen/4520/",  # Intretinerea si repararea autovehiculelor
        "https://www.listafirme.ro/caen/4619/",  # Intermedieri in comertul cu produse diverse
        "https://www.listafirme.ro/caen/4639/",  # Comert cu ridicata nespecializat de produse alimentare, bauturi si tutun
        "https://www.listafirme.ro/caen/4690/",  # Comert cu ridicata nespecializat
        "https://www.listafirme.ro/caen/4778/",  # Comert cu amanuntul al altor bunuri noi, in magazine specializate
        
        # Servicii profesionale
        "https://www.listafirme.ro/caen/6920/",  # Activitati de contabilitate si audit financiar; consultanta in domeniul fiscal
        "https://www.listafirme.ro/caen/7022/",  # Activitati de consultanta pentru afaceri si management
        "https://www.listafirme.ro/caen/7111/",  # Activitati de arhitectura
        "https://www.listafirme.ro/caen/7112/",  # Activitati de inginerie si consultanta tehnica legate de acestea
        "https://www.listafirme.ro/caen/7311/",  # Activitati ale agentiilor de publicitate
        "https://www.listafirme.ro/caen/7320/",  # Activitati de studiere a pietei si de sondare a opiniei publice
        "https://www.listafirme.ro/caen/7410/",  # Activitati de design specializat
        "https://www.listafirme.ro/caen/7420/",  # Activitati fotografice
        "https://www.listafirme.ro/caen/7490/",  # Alte activitati profesionale, stiintifice si tehnice
        
        # Transport
        "https://www.listafirme.ro/caen/4941/",  # Transporturi rutiere de marfuri
        "https://www.listafirme.ro/caen/4942/",  # Servicii de mutare
        "https://www.listafirme.ro/caen/5229/",  # Alte activitati anexe pentru transporturi
        "https://www.listafirme.ro/caen/5320/",  # Alte activitati postale si de curier
        
        # HoReCa
        "https://www.listafirme.ro/caen/5610/",  # Restaurante
        "https://www.listafirme.ro/caen/5630/",  # Baruri si alte activitati de servire a bauturilor
        "https://www.listafirme.ro/caen/5510/",  # Hoteluri si alte facilitati de cazare similare
        "https://www.listafirme.ro/caen/5520/",  # Facilitati de cazare pentru vacante si perioade de scurta durata
        
        # Productie
        "https://www.listafirme.ro/caen/1071/",  # Fabricarea painii; fabricarea prajiturilor si a produselor proaspete de patiserie
        "https://www.listafirme.ro/caen/1392/",  # Fabricarea articolelor confectionate din textile (cu exceptia imbracamintei)
        "https://www.listafirme.ro/caen/1610/",  # Prelucrarea si rindeluirea lemnului
        "https://www.listafirme.ro/caen/2511/",  # Fabricarea de constructii metalice si parti componente ale structurilor metalice
        "https://www.listafirme.ro/caen/2562/",  # Operatiuni de mecanica generala
        "https://www.listafirme.ro/caen/3109/",  # Fabricarea altor mobilier
        
        # Servicii diverse
        "https://www.listafirme.ro/caen/8010/",  # Activitati de securitate privata
        "https://www.listafirme.ro/caen/8121/",  # Activitati generale de curatenie a cladirilor
        "https://www.listafirme.ro/caen/8122/",  # Activitati specializate de curatenie
        "https://www.listafirme.ro/caen/8130/",  # Activitati de intretinere peisagistica
        "https://www.listafirme.ro/caen/8559/",  # Alte forme de invatamant
        "https://www.listafirme.ro/caen/9602/",  # Coafura si alte activitati de infrumusetare
        "https://www.listafirme.ro/caen/9609/",  # Alte activitati de servicii
    ]
    
    # Fisier checkpoint
    CHECKPOINT_FILE = "crawler_checkpoint.json"
    
    def __init__(
        self,
        rate_limit: float = 2.0,
        max_retries: int = 3,
        timeout: int = 30,
        user_agent: Optional[str] = None,
        use_checkpoint: bool = True
    ):
        """
        Initializeaza crawler-ul.
        
        Args:
            rate_limit: Delay in secunde intre cereri (default: 2.0)
            max_retries: Numar maxim de retry-uri (default: 3)
            timeout: Timeout pentru cereri in secunde (default: 30)
            user_agent: User agent custom (default: None)
        """
        self.rate_limit = rate_limit
        self.timeout = timeout
        self.use_checkpoint = use_checkpoint
        self.logger = setup_logger(self.__class__.__name__)
        
        # User agent
        self.user_agent = user_agent or (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        )
        
        # Configurare session cu retry strategy
        self.session = self._create_session(max_retries)
        
        # Scraper
        self.scraper = ListaFirmeScraper()
        
        # Statistici
        self.stats = {
            'pages_crawled': 0,
            'companies_found': 0,
            'companies_with_email_and_website': 0,
            'companies_skipped': 0,
            'errors': 0
        }
        
        # Timestamp ultima cerere
        self.last_request_time = 0
        
        # Set pentru URL-uri vizitate (evita duplicate)
        self.visited_urls = set()
    
    def _create_session(self, max_retries: int) -> requests.Session:
        """Creaza o sesiune HTTP cu retry strategy."""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _apply_rate_limit(self):
        """Aplica rate limiting intre cereri."""
        if self.rate_limit > 0:
            elapsed = time.time() - self.last_request_time
            if elapsed < self.rate_limit:
                sleep_time = self.rate_limit - elapsed
                time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Descarca o pagina HTML.
        
        Args:
            url: URL-ul paginii
        
        Returns:
            Continutul HTML sau None in caz de eroare
        """
        # Evita duplicate
        if url in self.visited_urls:
            self.logger.debug(f"Skipping already visited: {url}")
            return None
        
        # Aplicare rate limit
        self._apply_rate_limit()
        
        try:
            self.logger.info(f"Fetching: {url}")
            
            headers = {
                'User-Agent': self.user_agent,
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'ro-RO,ro;q=0.9,en-US;q=0.8,en;q=0.7',
            }
            
            response = self.session.get(
                url,
                headers=headers,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            
            self.visited_urls.add(url)
            
            self.logger.info(
                f"Successfully fetched {url} "
                f"(status: {response.status_code})"
            )
            
            return response.text
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                self.logger.error(
                    f"Rate limited (429) for {url}. "
                    "Consider increasing rate_limit parameter."
                )
            else:
                self.logger.error(f"HTTP error for {url}: {e}")
            self.stats['errors'] += 1
            return None
            
        except Exception as e:
            self.logger.error(f"Error fetching {url}: {e}")
            self.stats['errors'] += 1
            return None
    
    def crawl_auto(
        self,
        max_companies: int = 100,
        start_urls: Optional[List[str]] = None,
        progress_callback=None
    ) -> List[Dict[str, str]]:
        """
        Crawl automat - gaseste si proceseaza companii automat.
        
        Args:
            max_companies: Numar maxim de companii de colectat
            start_urls: URL-uri de start custom (default: foloseste START_URLS)
            progress_callback: Functie callback(company_data, current, total) pentru progress
        
        Returns:
            Lista de dictionare cu datele companiilor
        """
        self.logger.info(
            f"Starting AUTO CRAWL "
            f"(max_companies: {max_companies}, rate_limit: {self.rate_limit}s)"
        )
        
        # Incearca sa incarce checkpoint
        companies, urls_to_process, visited_urls_set = self.load_checkpoint()
        
        if companies is not None:
            # Checkpoint incarcat - continua de unde a ramas
            self.logger.info(
                f"CONTINUARE din checkpoint: "
                f"{len(companies)} companii deja colectate, "
                f"{len(urls_to_process)} URL-uri ramase"
            )
            self.visited_urls = visited_urls_set
        else:
            # Start nou
            companies = []
            urls_to_process = start_urls or self.START_URLS.copy()
            self.logger.info(f"Start NOU: {len(urls_to_process)} URL-uri de procesat")
        
        try:
            while len(companies) < max_companies and urls_to_process:
                # Ia primul URL din coada
                current_url = urls_to_process.pop(0)
                
                self.logger.info(
                    f"Processing URL {len(self.visited_urls) + 1}: {current_url} "
                    f"(companies so far: {len(companies)}/{max_companies})"
                )
                
                # Descarca pagina
                html = self.fetch_page(current_url)
                if not html:
                    continue
                
                self.stats['pages_crawled'] += 1
                
                # Detecteaza tipul paginii
                if self._is_company_page(current_url):
                    # E pagina de companie - extrage datele
                    company_data = self.scraper.parse_company_page(html, current_url)
                    if company_data:
                        companies.append(company_data)
                        self.stats['companies_with_email_and_website'] += 1
                        self.logger.info(
                            f"✓ Company added: {company_data['name']} "
                            f"({len(companies)}/{max_companies})"
                        )
                        
                        # Callback pentru progress
                        if progress_callback:
                            try:
                                progress_callback(company_data, len(companies), max_companies)
                            except Exception as e:
                                self.logger.error(f"Error in progress callback: {e}")
                        
                        # Salveaza checkpoint la fiecare 5 companii
                        if len(companies) % 5 == 0:
                            self.save_checkpoint(companies, urls_to_process, self.visited_urls)
                    else:
                        self.stats['companies_skipped'] += 1
                        self.logger.debug("✗ Company skipped (no email or website)")
                
                else:
                    # E pagina de listare - extrage link-uri de companii
                    company_links = self.scraper.extract_company_links(html, current_url)
                    self.stats['companies_found'] += len(company_links)
                    
                    self.logger.info(f"Found {len(company_links)} company links on this page")
                    
                    # PROCESEAZA IMEDIAT toate companiile de pe aceasta pagina
                    for company_link in company_links:
                        if len(companies) >= max_companies:
                            break
                        
                        if company_link in self.visited_urls:
                            continue
                        
                        # Fetch company page
                        company_html = self.fetch_page(company_link)
                        if not company_html:
                            continue
                        
                        self.stats['pages_crawled'] += 1
                        
                        # Extract company data
                        company_data = self.scraper.parse_company_page(company_html, company_link)
                        if company_data:
                            companies.append(company_data)
                            self.stats['companies_with_email_and_website'] += 1
                            self.logger.info(
                                f"Company added: {company_data['name']} "
                                f"({len(companies)}/{max_companies})"
                            )
                            
                            # Callback pentru progress
                            if progress_callback:
                                try:
                                    should_continue = progress_callback(company_data, len(companies), max_companies)
                                    # Daca callback-ul returneaza False, opreste crawl-ul
                                    if should_continue is False:
                                        self.logger.info("Crawl stopped by callback (user pressed STOP)")
                                        return companies
                                except Exception as e:
                                    self.logger.error(f"Error in progress callback: {e}")
                            
                            # Salveaza checkpoint la fiecare 5 companii
                            if len(companies) % 5 == 0:
                                self.save_checkpoint(companies, urls_to_process, self.visited_urls)
                        else:
                            self.stats['companies_skipped'] += 1
                            self.logger.debug(f"Company skipped (no email or website): {company_link}")
                    
                    # Dupa ce am procesat toate companiile, cauta pagina urmatoare
                    next_url = self.scraper.extract_next_page_url(html, current_url)
                    if next_url and next_url not in self.visited_urls:
                        # Adauga la inceputul cozii (prioritate pentru paginare)
                        urls_to_process.insert(0, next_url)
                        self.logger.info(f"Found next page: {next_url}")
                
                # Verifica daca am ajuns la target
                if len(companies) >= max_companies:
                    self.logger.info(
                        f"Reached target of {max_companies} companies!"
                    )
                    break
            
            self.logger.info(
                f"Crawl completed. Stats: {self.stats}"
            )
            
        except KeyboardInterrupt:
            self.logger.info("Crawl interrupted by user")
            # Salveaza checkpoint la oprire
            self.save_checkpoint(companies, urls_to_process, self.visited_urls)
        
        except Exception as e:
            self.logger.error(f"Unexpected error during crawl: {e}")
            self.stats['errors'] += 1
            # Salveaza checkpoint in caz de eroare
            self.save_checkpoint(companies, urls_to_process, self.visited_urls)
        
        # Salveaza checkpoint final
        if len(companies) >= max_companies:
            # Crawl complet - sterge checkpoint
            self.clear_checkpoint()
            self.logger.info("Crawl complet - checkpoint sters")
        else:
            # Crawl incomplet - pastreaza checkpoint
            self.save_checkpoint(companies, urls_to_process, self.visited_urls)
        
        return companies
    
    def _is_company_page(self, url: str) -> bool:
        """
        Detecteaza daca un URL este pagina de companie.
        
        Args:
            url: URL-ul de verificat
        
        Returns:
            True daca e pagina de companie, False altfel
        """
        # Pattern: /nume-firma-cui/
        pattern = re.compile(r'/[a-z0-9-]+-\d{6,10}/?$')
        return bool(pattern.search(url))
    
    def get_stats(self) -> Dict[str, int]:
        """
        Returneza statisticile crawl-ului.
        
        Returns:
            Dict cu statistici
        """
        return self.stats.copy()
    
    def close(self):
        """Inchide sesiunea HTTP."""
        if self.session:
            self.session.close()
            self.logger.info("Session closed")
    
    def save_checkpoint(self, companies: List[Dict], urls_to_process: List[str], visited_urls: set):
        """
        Salveaza progresul crawl-ului intr-un fisier checkpoint.
        
        Args:
            companies: Lista de companii colectate pana acum
            urls_to_process: URL-uri ramase de procesat
            visited_urls: URL-uri deja vizitate
        """
        if not self.use_checkpoint:
            return
        
        checkpoint_data = {
            'timestamp': datetime.now().isoformat(),
            'companies': companies,
            'urls_to_process': urls_to_process,
            'visited_urls': list(visited_urls),
            'stats': self.stats
        }
        
        try:
            with open(self.CHECKPOINT_FILE, 'w', encoding='utf-8') as f:
                json.dump(checkpoint_data, f, ensure_ascii=False, indent=2)
            self.logger.info(f"Checkpoint salvat: {len(companies)} companii, {len(urls_to_process)} URL-uri ramase")
        except Exception as e:
            self.logger.error(f"Eroare la salvare checkpoint: {e}")
    
    def load_checkpoint(self):
        """
        Incarca progresul din fisierul checkpoint.
        
        Returns:
            Tuple (companies, urls_to_process, visited_urls) sau (None, None, None) daca nu exista checkpoint
        """
        if not self.use_checkpoint or not os.path.exists(self.CHECKPOINT_FILE):
            return None, None, None
        
        try:
            with open(self.CHECKPOINT_FILE, 'r', encoding='utf-8') as f:
                checkpoint_data = json.load(f)
            
            companies = checkpoint_data.get('companies', [])
            urls_to_process = checkpoint_data.get('urls_to_process', [])
            visited_urls = set(checkpoint_data.get('visited_urls', []))
            
            # Restaureaza si statisticile
            if 'stats' in checkpoint_data:
                self.stats = checkpoint_data['stats']
            
            self.logger.info(
                f"Checkpoint incarcat: {len(companies)} companii, "
                f"{len(urls_to_process)} URL-uri ramase, "
                f"{len(visited_urls)} URL-uri vizitate"
            )
            
            return companies, urls_to_process, visited_urls
            
        except Exception as e:
            self.logger.error(f"Eroare la incarcare checkpoint: {e}")
            return None, None, None
    
    def clear_checkpoint(self):
        """Sterge fisierul checkpoint."""
        if os.path.exists(self.CHECKPOINT_FILE):
            try:
                os.remove(self.CHECKPOINT_FILE)
                self.logger.info("Checkpoint sters")
            except Exception as e:
                self.logger.error(f"Eroare la stergere checkpoint: {e}")

