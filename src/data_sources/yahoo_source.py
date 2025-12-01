import yfinance as yf
from typing import Dict, Optional

class YahooSource:
    def get_financials(self, ticker: str) -> Dict[str, any]:
        """
        Retrieves financial data for a specific Ticker from Yahoo Finance.
        Returns a standardized dictionary.
        """
        print(f"Fetching Yahoo Finance data for {ticker}...")
        
        # Ensure ticker has .SA suffix for B3 if not present
        if not ticker.endswith(".SA"):
            ticker = f"{ticker}.SA"
            
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            financials = stock.financials
            balance_sheet = stock.balance_sheet
            
            # Extract data
            data = {}
            
            # Yahoo keys vary, let's try to map common ones
            # info dict is usually easier for current snapshot, 
            # but financials df is better for historical.
            # Let's use 'info' for simplicity of "current" data, 
            # or financials.iloc[:, 0] for latest year.
            
            # Using .info (often TTM or most recent)
            data['receita_liquida'] = info.get('totalRevenue')
            data['lucro_liquido'] = info.get('netIncomeToCommon')
            data['ebitda'] = info.get('ebitda')
            data['patrimonio_liquido'] = info.get('totalStockholderEquity') # Might be in balance sheet
            data['ativo_total'] = info.get('totalAssets')
            data['divida_total'] = info.get('totalDebt')
            
            # Fallback to balance sheet if info is missing key fields
            if not data['patrimonio_liquido'] and not balance_sheet.empty:
                try:
                    data['patrimonio_liquido'] = balance_sheet.loc['Stockholders Equity'].iloc[0]
                except:
                    pass
                    
            if not data['ativo_total'] and not balance_sheet.empty:
                try:
                    data['ativo_total'] = balance_sheet.loc['Total Assets'].iloc[0]
                except:
                    pass

            return data
            
        except Exception as e:
            print(f"Error processing Yahoo Finance: {e}")
            return {}
