"""
Exporter pentru salvarea datelor în CSV și JSON.
"""

import csv
import json
from pathlib import Path
from typing import List, Dict

from .utils import setup_logger


class DataExporter:
    """
    Exporter pentru salvarea datelor companiilor în CSV sau JSON.
    """
    
    # Header pentru CSV
    CSV_FIELDNAMES = ['name', 'email', 'website', 'city', 'phone', 'profile_url']
    
    def __init__(self):
        """Inițializează exporter-ul."""
        self.logger = setup_logger(self.__class__.__name__)
    
    def export_csv(
        self,
        data: List[Dict[str, str]],
        output_path: str,
        append: bool = False
    ) -> bool:
        """
        Exportă datele în format CSV.
        
        Args:
            data: Lista de dicționare cu datele companiilor
            output_path: Calea către fișierul de output
            append: Dacă True, adaugă la fișierul existent (default: False)
        
        Returns:
            True dacă exportul a reușit, False altfel
        """
        try:
            if not data:
                self.logger.warning("No data to export")
                return False
            
            # Creăm directorul dacă nu există
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Determinăm modul de deschidere
            mode = 'a' if append and output_file.exists() else 'w'
            write_header = mode == 'w' or not output_file.exists()
            
            self.logger.info(
                f"Exporting {len(data)} companies to CSV: {output_path} "
                f"(mode: {mode}, write_header: {write_header})"
            )
            
            with open(output_path, mode, newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=self.CSV_FIELDNAMES,
                    extrasaction='ignore'
                )
                
                if write_header:
                    writer.writeheader()
                
                writer.writerows(data)
            
            self.logger.info(f"Successfully exported to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {e}")
            return False
    
    def export_json(
        self,
        data: List[Dict[str, str]],
        output_path: str,
        pretty: bool = True
    ) -> bool:
        """
        Exportă datele în format JSON.
        
        Args:
            data: Lista de dicționare cu datele companiilor
            output_path: Calea către fișierul de output
            pretty: Dacă True, formatează JSON cu indentare (default: True)
        
        Returns:
            True dacă exportul a reușit, False altfel
        """
        try:
            if not data:
                self.logger.warning("No data to export")
                return False
            
            # Creăm directorul dacă nu există
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            self.logger.info(
                f"Exporting {len(data)} companies to JSON: {output_path}"
            )
            
            with open(output_path, 'w', encoding='utf-8') as f:
                if pretty:
                    json.dump(
                        data,
                        f,
                        indent=2,
                        ensure_ascii=False
                    )
                else:
                    json.dump(data, f, ensure_ascii=False)
            
            self.logger.info(f"Successfully exported to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting to JSON: {e}")
            return False
    
    def export(
        self,
        data: List[Dict[str, str]],
        output_path: str,
        format: str = 'csv',
        **kwargs
    ) -> bool:
        """
        Exportă datele în formatul specificat.
        
        Args:
            data: Lista de dicționare cu datele companiilor
            output_path: Calea către fișierul de output
            format: Formatul de export ('csv' sau 'json')
            **kwargs: Argumente adiționale pentru export
        
        Returns:
            True dacă exportul a reușit, False altfel
        """
        if format.lower() == 'csv':
            return self.export_csv(data, output_path, **kwargs)
        elif format.lower() == 'json':
            return self.export_json(data, output_path, **kwargs)
        else:
            self.logger.error(f"Unsupported format: {format}")
            return False
    
    def read_csv(self, input_path: str) -> List[Dict[str, str]]:
        """
        Citește date din fișier CSV.
        
        Args:
            input_path: Calea către fișierul CSV
        
        Returns:
            Lista de dicționare cu datele
        """
        try:
            data = []
            
            with open(input_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data.append(row)
            
            self.logger.info(f"Read {len(data)} entries from {input_path}")
            return data
            
        except FileNotFoundError:
            self.logger.error(f"File not found: {input_path}")
            return []
        except Exception as e:
            self.logger.error(f"Error reading CSV: {e}")
            return []
    
    def read_json(self, input_path: str) -> List[Dict[str, str]]:
        """
        Citește date din fișier JSON.
        
        Args:
            input_path: Calea către fișierul JSON
        
        Returns:
            Lista de dicționare cu datele
        """
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                self.logger.error("JSON file does not contain a list")
                return []
            
            self.logger.info(f"Read {len(data)} entries from {input_path}")
            return data
            
        except FileNotFoundError:
            self.logger.error(f"File not found: {input_path}")
            return []
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON: {e}")
            return []
        except Exception as e:
            self.logger.error(f"Error reading JSON: {e}")
            return []

