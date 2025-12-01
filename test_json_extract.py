import requests
from bs4 import BeautifulSoup
import json
import re

url = 'https://investidor10.com.br/acoes/wege3/'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

print("Searching for JSON data in scripts...\n")

for idx, script in enumerate(soup.find_all('script')):
    if not script.string:
        continue
    
    script_text = script.string
    
    # Look for financial keywords
    if any(kw in script_text.lower() for kw in ['receita', 'lucro', 'ebitda', 'patrimonio']):
        print(f"=== SCRIPT {idx} (contains financial data) ===")
        
        # Try to extract JSON objects
        # Pattern 1: var data = {...}
        matches = re.findall(r'(?:var|let|const)\s+\w+\s*=\s*(\{[^;]+\})', script_text, re.DOTALL)
        
        for match_idx, match in enumerate(matches):
            try:
                # Try to parse as JSON
                data = json.loads(match)
                print(f"  ✓ Found valid JSON object {match_idx}")
                print(f"    Keys: {list(data.keys())[:10]}")
                
                # Save it
                filename = f"script_{idx}_obj_{match_idx}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"    Saved to {filename}")
            except:
                pass
        
        # Pattern 2: Just {...} objects
        json_objects = re.findall(r'\{[^{}]*(?:"receita"|"lucro"|"ebitda")[^{}]*\}', script_text)
        for obj_idx, obj in enumerate(json_objects):
            try:
                data = json.loads(obj)
                print(f"  ✓ Found inline JSON {obj_idx}")
                print(f"    Keys: {list(data.keys())}")
            except:
                pass
        
        # Show first 500 chars of script
        print(f"\n  First 500 chars:\n  {script_text[:500]}\n")
        print("="*60 + "\n")
