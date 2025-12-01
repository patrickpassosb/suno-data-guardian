import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional
import re

class Investidor10Source:
    def __init__(self):
        self.base_url = "https://investidor10.com.br/acoes"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7"
        }
    
    def _parse_brazilian_number(self, value_str: str) -> Optional[float]:
        """
        Converts Brazilian number format to float.
        Examples:
            "1.234,56" -> 1234.56
            "R$ 1.234,56" -> 1234.56
            "1,23 B" -> 1230000000
            "1,23 M" -> 1230000
        """
        if not value_str or value_str.strip() in ['-', 'N/A', '', 'n/a']:
            return None
            
        try:
            # Remove currency symbols and spaces
            clean = value_str.replace('R$', '').replace('%', '').strip()
            
            # Handle billions/millions
            multiplier = 1
            if 'B' in clean.upper() or 'BI' in clean.upper():
                multiplier = 1_000_000_000
                clean = re.sub(r'[Bb][Ii]?', '', clean).strip()
            elif 'M' in clean.upper() or 'MI' in clean.upper():
                multiplier = 1_000_000
                clean = re.sub(r'[Mm][Ii]?', '', clean).strip()
            elif 'K' in clean.upper():
                multiplier = 1_000
                clean = clean.upper().replace('K', '').strip()
            
            # Convert Brazilian format: 1.234,56 -> 1234.56
            clean = clean.replace('.', '').replace(',', '.')
            
            return float(clean) * multiplier
        except:
            return None
    
    def get_financials(self, ticker: str) -> Dict[str, any]:
        """
        Scrapes Investidor10 for financial data.
        This is the PRIMARY data source.
        """
        ticker = ticker.upper().replace('.SA', '')
        url = f"{self.base_url}/{ticker.lower()}/"
        
        print(f"Fetching Investidor10 data for {ticker} from {url}...")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            
            data = {}
            
            # Investidor10 uses specific table structure
            # Look for tables with class "_card-body" or similar
            tables = soup.find_all('table')
            
            # Mapping of field names to possible labels in Portuguese
            field_mappings = {
                'receita_liquida': ['receita líquida', 'receita'],
                'lucro_liquido': ['lucro líquido', 'lucro'],
                'patrimonio_liquido': ['patrimônio líquido', 'pl'],
                'ebitda': ['ebitda', 'ebit'],
                'margem_liquida': ['margem líquida', 'marg. líquida'],
                'divida_liquida': ['dívida líquida', 'dív. líquida'],
                'roe': ['roe'],
                'roic': ['roic'],
                'ativo_total': ['ativo total', 'ativos']
            }
            
            # Search through all tables
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        # First cell is usually the label
                        label_text = cells[0].get_text(strip=True).lower()
                        
                        # Try to find the most recent value (usually last column or second column)
                        # Get the last non-empty cell
                        value_text = None
                        for cell in reversed(cells[1:]):
                            text = cell.get_text(strip=True)
                            if text and text not in ['-', 'N/A', '']:
                                value_text = text
                                break
                        
                        if not value_text:
                            continue
                        
                        # Match against our field mappings
                        for field, labels in field_mappings.items():
                            if any(label in label_text for label in labels):
                                parsed = self._parse_brazilian_number(value_text)
                                if parsed is not None and field not in data:
                                    data[field] = parsed
                                    print(f"  Found {field}: {value_text} -> {parsed}")
                                    break
            
            # Alternative: Look for specific divs with indicators
            # Investidor10 often uses divs with class containing "indicador" or "_card"
            indicator_divs = soup.find_all('div', class_=re.compile('indicador|card', re.I))
            
            for div in indicator_divs:
                # Look for title/label
                title_elem = div.find(['h3', 'h4', 'span', 'strong'])
                if title_elem:
                    title_text = title_elem.get_text(strip=True).lower()
                    
                    # Look for value
                    value_elem = div.find('span', class_=re.compile('value|valor', re.I))
                    if not value_elem:
                        # Try to find any span with a number
                        all_spans = div.find_all('span')
                        for span in all_spans:
                            text = span.get_text(strip=True)
                            if re.search(r'\d', text):
                                value_elem = span
                                break
                    
                    if value_elem:
                        value_text = value_elem.get_text(strip=True)
                        
                        for field, labels in field_mappings.items():
                            if any(label in title_text for label in labels):
                                parsed = self._parse_brazilian_number(value_text)
                                if parsed is not None and field not in data:
                                    data[field] = parsed
                                    print(f"  Found {field}: {value_text} -> {parsed}")
                                    break
            
            if not data:
                print(f"  WARNING: No data extracted from Investidor10 for {ticker}")
                print(f"  Page title: {soup.title.string if soup.title else 'N/A'}")
            else:
                print(f"  Investidor10 extracted {len(data)} fields")
            
            return data
            
        except Exception as e:
            print(f"Error fetching Investidor10: {e}")
            import traceback
            traceback.print_exc()
            return {}
