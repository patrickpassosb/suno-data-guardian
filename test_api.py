import requests
import json

ticker = 'WEGE3'
base_url = 'https://investidor10.com.br'

# Common API patterns
api_endpoints = [
    f'/api/acoes/{ticker.lower()}',
    f'/api/stocks/{ticker.lower()}',
    f'/api/v1/acoes/{ticker.lower()}',
    f'/acoes/{ticker.lower()}/indicadores',
    f'/acoes/{ticker.lower()}/dados',
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json',
    'Referer': f'https://investidor10.com.br/acoes/{ticker.lower()}/'
}

print(f"Testing API endpoints for {ticker}...\n")

for endpoint in api_endpoints:
    url = base_url + endpoint
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"✓ {endpoint}: Status {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"  JSON keys: {list(data.keys())[:10]}")
                
                # Save successful response
                filename = f"api_response_{endpoint.replace('/', '_')}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"  Saved to {filename}\n")
            except:
                print(f"  Not JSON, content type: {response.headers.get('content-type')}\n")
    except Exception as e:
        print(f"✗ {endpoint}: {str(e)}\n")
