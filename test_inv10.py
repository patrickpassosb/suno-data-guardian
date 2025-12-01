import requests
from bs4 import BeautifulSoup

url = 'https://investidor10.com.br/acoes/wege3/'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.content, 'lxml')

# Find all tables
tables = soup.find_all('table')
print(f'Found {len(tables)} tables\n')

# Check for specific text
for idx, table in enumerate(tables):
    text = table.get_text()
    if any(keyword in text.lower() for keyword in ['receita', 'lucro', 'ebitda']):
        print(f'=== TABLE {idx} (contains financial data) ===')
        rows = table.find_all('tr')
        for row in rows[:5]:  # First 5 rows
            cells = [cell.get_text(strip=True) for cell in row.find_all(['th', 'td'])]
            print(' | '.join(cells))
        print()
