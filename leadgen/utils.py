"""
Utilități pentru lead generator: validare, normalizare, robots.txt checker.
"""

import re
import logging
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
from typing import Optional


# Configurare logging
def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Configurează și returnează un logger.
    
    Args:
        name: Numele logger-ului
        level: Nivelul de logging (DEBUG, INFO, WARNING, ERROR)
    
    Returns:
        Logger configurat
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger


# Pattern pentru validare email
EMAIL_PATTERN = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')


def validate_email(email: str) -> bool:
    """
    Validează dacă un string este un email valid.
    
    Args:
        email: String-ul de verificat
    
    Returns:
        True dacă este email valid, False altfel
    """
    if not email or not isinstance(email, str):
        return False
    
    email = email.strip()
    return bool(EMAIL_PATTERN.fullmatch(email))


def extract_email(text: str) -> Optional[str]:
    """
    Extrage primul email valid dintr-un text.
    
    Args:
        text: Textul în care se caută email
    
    Returns:
        Email-ul găsit sau None
    """
    if not text:
        return None
    
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else None


def normalize_url(url: str, base_url: Optional[str] = None) -> str:
    """
    Normalizează un URL (adaugă schema dacă lipsește, rezolvă relative URLs).
    
    Args:
        url: URL-ul de normalizat
        base_url: URL de bază pentru URL-uri relative
    
    Returns:
        URL normalizat
    """
    if not url:
        return ""
    
    url = url.strip()
    
    # Dacă avem base_url și url este relativ, îl rezolvăm
    if base_url and not urlparse(url).scheme:
        url = urljoin(base_url, url)
    
    # Dacă nu are schemă, adăugăm http://
    parsed = urlparse(url)
    if not parsed.scheme:
        url = f"http://{url}"
    
    return url


def is_valid_url(url: str) -> bool:
    """
    Verifică dacă un URL este valid.
    
    Args:
        url: URL-ul de verificat
    
    Returns:
        True dacă URL-ul este valid, False altfel
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


class RobotsChecker:
    """
    Checker pentru robots.txt care verifică dacă un URL poate fi accesat.
    """
    
    def __init__(self, user_agent: str = "*"):
        """
        Inițializează checker-ul.
        
        Args:
            user_agent: User agent pentru verificare
        """
        self.user_agent = user_agent
        self.parsers = {}
        self.logger = setup_logger(self.__class__.__name__)
    
    def can_fetch(self, url: str) -> bool:
        """
        Verifică dacă un URL poate fi accesat conform robots.txt.
        
        Args:
            url: URL-ul de verificat
        
        Returns:
            True dacă URL-ul poate fi accesat, False altfel
        """
        try:
            parsed = urlparse(url)
            base_url = f"{parsed.scheme}://{parsed.netloc}"
            
            # Dacă nu avem parser pentru acest domeniu, îl creăm
            if base_url not in self.parsers:
                robots_url = urljoin(base_url, "/robots.txt")
                parser = RobotFileParser()
                parser.set_url(robots_url)
                
                try:
                    parser.read()
                    self.parsers[base_url] = parser
                    self.logger.info(f"Loaded robots.txt from {robots_url}")
                except Exception as e:
                    self.logger.warning(
                        f"Could not load robots.txt from {robots_url}: {e}"
                    )
                    # Dacă nu putem încărca robots.txt, permitem accesul
                    return True
            
            parser = self.parsers.get(base_url)
            if parser:
                can_fetch = parser.can_fetch(self.user_agent, url)
                if not can_fetch:
                    self.logger.warning(
                        f"Access to {url} is disallowed by robots.txt"
                    )
                return can_fetch
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error checking robots.txt for {url}: {e}")
            # În caz de eroare, permitem accesul
            return True


def clean_text(text: str) -> str:
    """
    Curăță un text de whitespace excesiv.
    
    Args:
        text: Textul de curățat
    
    Returns:
        Text curățat
    """
    if not text:
        return ""
    
    # Înlocuiește multiple spații/newlines cu un singur spațiu
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

