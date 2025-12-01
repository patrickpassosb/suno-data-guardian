Suno Data Guardian - Investidor10 Priority Implementation
Goal Description
Restructure the application to use Investidor10 as the primary data source for financial fundamentals, replacing the current FNET-first approach. The new hierarchy is: Investidor10 → FNET → Yahoo Finance → PDF (fallback only).

User Review Required
IMPORTANT

Web Scraping: Investidor10 will be accessed via requests + BeautifulSoup4. This is a public website, but we'll implement respectful scraping (User-Agent, rate limiting).

Data Priority: Investidor10 data will always take precedence over FNET and Yahoo when all sources agree or have minor differences (<5%).

Proposed Changes
Dependencies
[MODIFY] 

requirements.txt
Add beautifulsoup4
Add lxml (parser for BeautifulSoup)
Data Sources (src/data_sources/)
[NEW] 

investidor10_source.py
Investidor10Source class
get_financials(ticker) method:
Scrapes https://investidor10.com.br/acoes/{ticker}/
Extracts: receita_liquida, lucro_liquido, patrimonio_liquido, ebitda, margem_liquida, divida_liquida, ROE, ROIC
Converts Brazilian number format (1.234,56 → 1234.56)
Returns standardized dict
Error handling for network issues and parsing failures
[MODIFY] 

fnet_source.py
Update docstrings to indicate it's now the secondary source
No functional changes needed
[MODIFY] 

yahoo_source.py
Update docstrings to indicate it's now the tertiary source (redundancy)
No functional changes needed
[MODIFY] 

pdf_source.py
Update docstrings to clearly mark as fallback only
Add comment: "Used ONLY if primary sources fail or diverge critically"
[MODIFY] 

source_manager.py
Complete rewrite of get_financials():
Call Investidor10 first
Call FNET second
Call Yahoo Finance third
Compare all three
If divergence > 5% → trigger PDF fallback
Merge with priority: Investidor10 > FNET > Yahoo > PDF
Update return structure:
{
    "investidor10": {...},
    "fnet": {...},
    "yahoo": {...},
    "pdf": {...},  # optional
    "merged": {...},
    "divergences": {...},
    "confidence": {...},
    "sources_used": [...]
}
Core Updates
[MODIFY] 

validator.py
Update validate_multi_source() to handle 4 sources
Update LLM prompt to compare Investidor10, FNET, Yahoo, and optionally PDF
Adjust confidence scoring based on new hierarchy
[MODIFY] 

ui_app.py
Update comparison table to show 4 columns: Investidor10, FNET, Yahoo, PDF
Highlight Investidor10 as primary source (visual indicator)
Update status messages to reflect new source order
Verification Plan
Automated Tests
Test Investidor10 scraping with WEGE3, PETR4, VALE3
Verify number parsing (Brazilian format)
Test full pipeline with all 4 sources
Verify merge logic prioritizes Investidor10
Manual Verification
Run Streamlit app
Input WEGE3 ticker
Verify Investidor10 data loads first
Check comparison table shows all sources
Verify PDF is NOT triggered when sources agree