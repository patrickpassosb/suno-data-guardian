import requests
from bs4 import BeautifulSoup
import json

url = 'https://investidor10.com.br/acoes/wege3/'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

# Look for __NEXT_DATA__
next_data = soup.find('script', {'id': '__NEXT_DATA__'})

if next_data and next_data.string:
    print("✓ Found __NEXT_DATA__ tag!")
    data = json.loads(next_data.string)
    
    # Save to file for analysis
    with open('next_data_wege3.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Saved to next_data_wege3.json")
    print(f"\nTop-level keys: {list(data.keys())}")
    
    if 'props' in data:
        print(f"Props keys: {list(data['props'].keys())}")
        if 'pageProps' in data['props']:
            print(f"PageProps keys: {list(data['props']['pageProps'].keys())}")
else:
    print("✗ __NEXT_DATA__ not found")
    
    # Fallback: look for any script with financial keywords
    print("\nSearching for alternative JSON sources...")
    for idx, script in enumerate(soup.find_all('script')):
        if script.string and any(kw in script.string.lower() for kw in ['receita', 'lucro', 'ebitda']):
            print(f"  Found potential data in script {idx}")
            print(f"  First 200 chars: {script.string[:200]}")
