"""
Scraper optimizat pentru listafirme.ro - structura reala.
"""

import re
from typing import Optional, Dict, List
from bs4 import BeautifulSoup

from .utils import (
    validate_email,
    normalize_url,
    is_valid_url,
    clean_text,
    setup_logger
)


class ListaFirmeScraper:
    """
    Scraper specializat pentru listafirme.ro bazat pe structura reala HTML.
    """
    
    def __init__(self):
        """Initializeaza scraper-ul."""
        self.logger = setup_logger(self.__class__.__name__)
    
    def parse_company_page(
        self,
        html: str,
        url: str
    ) -> Optional[Dict[str, str]]:
        """
        Parseaza o pagina de companie de pe listafirme.ro.
        
        Args:
            html: Continutul HTML al paginii
            url: URL-ul paginii (pentru context)
        
        Returns:
            Dict cu datele companiei sau None daca nu are email si website
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # Extrage datele
            name = self._extract_company_name(soup)
            emails = self._extract_emails(soup, html)
            websites = self._extract_websites(soup)
            city = self._extract_city(soup)
            phone = self._extract_phone(soup, html)
            
            # Validare: trebuie sa aiba email SI website
            if not emails or not websites:
                self.logger.debug(
                    f"Skipping company {name or 'Unknown'} - "
                    f"missing email={not emails} or website={not websites}"
                )
                return None
            
            # Ia primul email si primul website
            email = emails[0]
            website = websites[0]
            
            company_data = {
                'name': name or 'N/A',
                'email': email,
                'website': website,
                'city': city or 'N/A',
                'phone': phone or 'N/A',
                'profile_url': url
            }
            
            self.logger.info(f"Successfully parsed company: {company_data['name']}")
            return company_data
            
        except Exception as e:
            self.logger.error(f"Error parsing company page {url}: {e}")
            return None
    
    def _extract_company_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Extrage numele companiei din HTML."""
        # Cauta h1 cu numele companiei
        h1 = soup.find('h1')
        if h1:
            text = clean_text(h1.get_text())
            if text:
                return text
        
        # Fallback: cauta in title
        title = soup.find('title')
        if title:
            text = title.get_text()
            # Extrage numele inainte de " - ListaFirme"
            if ' - ' in text:
                text = text.split(' - ')[0]
            text = clean_text(text)
            if text:
                return text
        
        return None
    
    def _extract_emails(
        self,
        soup: BeautifulSoup,
        html: str
    ) -> List[str]:
        """Extrage toate email-urile valide din HTML."""
        emails = []
        
        # Metoda 1: Link-uri mailto
        mailto_links = soup.find_all('a', href=re.compile(r'^mailto:', re.I))
        for link in mailto_links:
            email = link['href'].replace('mailto:', '').strip()
            # Filtreaza email-urile listafirme.ro (sunt ale asistentei)
            if (validate_email(email) and 
                'listafirme' not in email.lower() and
                email not in emails):
                emails.append(email)
        
        # Metoda 2: Cauta in sectiunea de contact
        contact_section = soup.find('div', id='contact')
        if contact_section:
            # Cauta pattern email in text
            email_pattern = re.compile(
                r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            )
            text_emails = email_pattern.findall(contact_section.get_text())
            for email in text_emails:
                if (validate_email(email) and 
                    'listafirme' not in email.lower() and
                    email not in emails):
                    emails.append(email)
        
        # Metoda 3: Cauta in tot HTML-ul (fallback)
        if not emails:
            email_pattern = re.compile(
                r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            )
            text_emails = email_pattern.findall(html)
            for email in text_emails:
                if (validate_email(email) and 
                    'listafirme' not in email.lower() and
                    email not in emails):
                    emails.append(email)
        
        return emails
    
    def _extract_websites(self, soup: BeautifulSoup) -> List[str]:
        """Extrage toate website-urile valide din HTML."""
        websites = []
        
        # Cauta toate link-urile externe
        all_links = soup.find_all('a', href=True)
        
        # Filtre pentru link-uri de ignorat
        ignore_domains = [
            'listafirme.ro',
            'listafirme.eu',
            'facebook.com',
            'linkedin.com',
            'instagram.com',
            'youtube.com',
            'twitter.com',
            'google.com',
            'microsoft.com',
            'verificaretva.ro',
            'listamarci.ro',
            'wa.me',
            'whatsapp',
            'mailto:',
            'tel:',
            'emag.ro',
            'cel.ro',
            'jobs.'
        ]
        
        for link in all_links:
            href = link['href']
            
            # Verifica daca e link extern
            if href.startswith('http'):
                # Verifica daca nu e in lista de ignorat
                should_ignore = False
                for domain in ignore_domains:
                    if domain in href.lower():
                        should_ignore = True
                        break
                
                if not should_ignore:
                    url = normalize_url(href)
                    if is_valid_url(url) and url not in websites:
                        websites.append(url)
        
        return websites
    
    def _extract_city(self, soup: BeautifulSoup) -> Optional[str]:
        """Extrage orasul companiei din HTML."""
        # Cauta in tabel cu informatii
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    header = cells[0].get_text().strip().lower()
                    if 'localitate' in header or 'oras' in header:
                        value = clean_text(cells[1].get_text())
                        # Curata "Loc. " din fata
                        if value.startswith('Loc. '):
                            value = value[5:]
                        return value
        
        return None
    
    def _extract_phone(
        self,
        soup: BeautifulSoup,
        html: str
    ) -> Optional[str]:
        """Extrage telefonul companiei din HTML."""
        # Pattern pentru telefon romanesc
        phone_pattern = re.compile(
            r'(?:\+40|0040|0)\s*[237]\d{2}[\s.-]*\d{3}[\s.-]*\d{3}'
        )
        
        # Cauta in sectiunea de contact
        contact_section = soup.find('div', id='contact')
        if contact_section:
            phones = phone_pattern.findall(contact_section.get_text())
            if phones:
                # Ia primul telefon si curata-l
                phone = phones[0]
                # Inlocuieste 0040 cu +40
                phone = phone.replace('0040', '+40')
                # Sterge spatii si cratima
                phone = re.sub(r'[\s.-]', '', phone)
                return phone
        
        # Fallback: cauta in tot HTML-ul
        phones = phone_pattern.findall(html)
        if phones:
            phone = phones[0]
            phone = phone.replace('0040', '+40')
            phone = re.sub(r'[\s.-]', '', phone)
            return phone
        
        return None
    
    def extract_company_links(
        self,
        html: str,
        base_url: str
    ) -> List[str]:
        """
        Extrage link-uri catre profile de companii dintr-o pagina de listare.
        
        Args:
            html: Continutul HTML al paginii
            base_url: URL de baza pentru rezolvare link-uri relative
        
        Returns:
            Lista de URL-uri catre profile de companii
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            links = []
            
            # Pattern pentru link-uri catre companii pe listafirme.ro
            # Format: /nume-firma-cui/
            company_pattern = re.compile(
                r'/[a-z0-9-]+-\d{6,10}/'
            )
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                
                # Verifica daca match-uieste pattern-ul
                if company_pattern.search(href):
                    full_url = normalize_url(href, base_url)
                    if is_valid_url(full_url) and full_url not in links:
                        links.append(full_url)
            
            self.logger.info(f"Found {len(links)} company links")
            return links
            
        except Exception as e:
            self.logger.error(f"Error extracting company links: {e}")
            return []
    
    def extract_next_page_url(
        self,
        html: str,
        base_url: str
    ) -> Optional[str]:
        """
        Extrage URL-ul paginii urmatoare dintr-o pagina de listare.
        
        Args:
            html: Continutul HTML al paginii
            base_url: URL de baza pentru rezolvare link-uri relative
        
        Returns:
            URL-ul paginii urmatoare sau None
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # Cauta link catre pagina urmatoare
            # Listafirme.ro foloseste paginare cu ?page=X
            next_link = soup.find('a', {'aria-label': 'Next'})
            if not next_link:
                next_link = soup.find('a', text=re.compile(r'urm[aă]toarea', re.I))
            if not next_link:
                next_link = soup.find('a', class_=re.compile(r'next', re.I))
            
            if next_link and next_link.get('href'):
                next_url = normalize_url(next_link['href'], base_url)
                if is_valid_url(next_url):
                    self.logger.info(f"Found next page: {next_url}")
                    return next_url
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error extracting next page URL: {e}")
            return None

