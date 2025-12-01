import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional
import re

class FundamentusSource:
    def __init__(self):
        self.base_url = "https://www.fundamentus.com.br/detalhes.php"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
    
    def _parse_brazilian_number(self, value_str: str) -> Optional[float]:
        """
        Converts Brazilian number format to float.
        Examples:
            "1.234,56" -> 1234.56
            "1,23 B" -> 1230000000
            "1,23 M" -> 1230000
        """
        if not value_str or value_str.strip() in ['-', 'N/A', '', 'n/a', '?']:
            return None
            
        try:
            # Remove % and spaces
            clean = value_str.replace('%', '').strip()
            
            # Handle billions/millions
            multiplier = 1
            if 'B' in clean.upper() or 'BI' in clean.upper():
                multiplier = 1_000_000_000
                clean = re.sub(r'[Bb][Ii]?', '', clean).strip()
            elif 'M' in clean.upper() or 'MI' in clean.upper():
                multiplier = 1_000_000
                clean = re.sub(r'[Mm][Ii]?', '', clean).strip()
            
            # Convert Brazilian format: 1.234,56 -> 1234.56
            clean = clean.replace('.', '').replace(',', '.')
            
            return float(clean) * multiplier
        except:
            return None
    
    def get_financials(self, ticker: str) -> Dict[str, any]:
        """
        Scrapes Fundamentus for financial data.
        This is the PRIMARY data source (HTML static - very reliable).
        """
        ticker = ticker.upper().replace('.SA', '')
        
        print(f"Fetching Fundamentus data for {ticker}...")
        
        try:
            params = {'papel': ticker}
            response = requests.get(self.base_url, params=params, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            
            data = {}
            
            # Fundamentus uses tables with class "w728"
            tables = soup.find_all('table', class_='w728')
            
            if not tables:
                print(f"  WARNING: No tables found for {ticker}")
                return {}
            
            # Mapping of Fundamentus labels to our standardized fields
            field_mappings = {
                'receita_liquida': ['Receita Líquida', 'Rec. Líquida'],
                'lucro_liquido': ['Lucro Líquido', 'Lucro Liq.'],
                'ebitda': ['EBITDA'],
                'patrimonio_liquido': ['Patrim. Líq', 'Patrimônio Líq'],
                'ativo_total': ['Ativo Total', 'Ativos'],
                'margem_liquida': ['Marg. Líquida'],
                'divida_liquida': ['Dív. Líquida'],
                'roe': ['ROE'],
                'roic': ['ROIC']
            }
            
            # Extract data from all tables
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        # First cell is label, second is value
                        label_text = cells[0].get_text(strip=True)
                        value_text = cells[1].get_text(strip=True)
                        
                        # Match against our field mappings
                        for field, labels in field_mappings.items():
                            if any(label in label_text for label in labels):
                                parsed = self._parse_brazilian_number(value_text)
                                if parsed is not None and field not in data:
                                    data[field] = parsed
                                    print(f"  ✓ {field}: {value_text} -> {parsed}")
                                    break
            
            if not data:
                print(f"  WARNING: No financial data extracted for {ticker}")
            else:
                print(f"  ✓ Fundamentus extracted {len(data)} fields")
            
            return data
            
        except Exception as e:
            print(f"Error fetching Fundamentus: {e}")
            import traceback
            traceback.print_exc()
            return {}
