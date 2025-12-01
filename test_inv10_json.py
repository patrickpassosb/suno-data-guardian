import requests
from bs4 import BeautifulSoup
import re
import json

url = 'https://investidor10.com.br/acoes/wege3/'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

r = requests.get(url, headers=headers)
html = r.text

# Look for JSON data in script tags
soup = BeautifulSoup(html, 'lxml')
scripts = soup.find_all('script')

print(f'Found {len(scripts)} script tags\n')

# Search for patterns that might contain financial data
patterns = [
    r'receita.*?(\d+\.?\d*)',
    r'lucro.*?(\d+\.?\d*)',
    r'ebitda.*?(\d+\.?\d*)',
]

for idx, script in enumerate(scripts):
    script_text = script.string if script.string else ''
    
    # Check if contains financial keywords
    if any(keyword in script_text.lower() for keyword in ['receita', 'lucro', 'ebitda', 'patrimonio']):
        print(f'=== SCRIPT {idx} (contains financial keywords) ===')
        print(script_text[:500])
        print('...\n')

# Also check for data attributes
divs_with_data = soup.find_all('div', attrs={'data-value': True})
print(f'\nFound {len(divs_with_data)} divs with data-value attribute')
for div in divs_with_data[:5]:
    print(f'  {div.get("data-value")} - {div.get_text(strip=True)[:50]}')
