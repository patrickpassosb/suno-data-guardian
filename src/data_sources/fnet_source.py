import pandas as pd
import requests
import zipfile
import io
import os
from typing import Dict, Optional

class FNETSource:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        
    def _download_and_read_csv(self, url: str, filename_pattern: str) -> pd.DataFrame:
        """
        Downloads a ZIP from CVM, extracts the specific CSV, and returns a DataFrame.
        """
        print(f"Downloading FNET data from: {url}")
        try:
            # Robust download with retry logic (reusing logic from cvm_downloader roughly)
            session = requests.Session()
            retry_strategy = requests.adapters.Retry(
                total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504]
            )
            adapter = requests.adapters.HTTPAdapter(max_retries=retry_strategy)
            session.mount("https://", adapter)
            session.mount("http://", adapter)
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Upgrade-Insecure-Requests": "1"
            }
            
            response = session.get(url, headers=headers, timeout=60, verify=False, stream=True)
            response.raise_for_status()
            
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                # Find the target CSV
                candidates = [f for f in z.namelist() if filename_pattern in f and f.endswith('.csv')]
                if not candidates:
                    print(f"Pattern {filename_pattern} not found in ZIP.")
                    return pd.DataFrame()
                
                target = candidates[0]
                print(f"Extracting {target}...")
                with z.open(target) as f:
                    return pd.read_csv(f, sep=';', encoding='ISO-8859-1')
                    
        except Exception as e:
            print(f"Error downloading/reading FNET data: {e}")
            return pd.DataFrame()

    def get_financials(self, cnpj: str, year: int) -> Dict[str, any]:
        """
        Retrieves financial data for a specific CNPJ and Year from CVM DFP.
        Returns a standardized dictionary.
        """
        # Clean CNPJ
        cnpj_clean = ''.join(filter(str.isdigit, cnpj))
        if len(cnpj_clean) == 14:
            # Format to XX.XXX.XXX/XXXX-XX if needed, but CVM CSV usually uses formatted or raw.
            # Let's check the CSV format later. Usually it is formatted.
            pass
            
        # URLs for DFP (Demonstrações Financeiras Padronizadas)
        # DRE: Demonstração do Resultado
        # BPA: Balanço Patrimonial Ativo
        # BPP: Balanço Patrimonial Passivo
        
        base_url = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS"
        url_dre = f"{base_url}/dfp_cia_aberta_{year}.zip" 
        # Note: The ZIP contains ALL tables (DRE, BPA, BPP, etc.) usually.
        # Let's download the ZIP once and extract what we need if possible, 
        # but for simplicity/modularity, we might download it multiple times or cache it.
        # Given the file size, caching is better. But for this prototype, let's just download.
        # Actually, the ZIP `dfp_cia_aberta_YYYY.zip` contains ALL CSVs.
        
        print(f"Fetching FNET data for CNPJ {cnpj} Year {year}...")
        
        # We need to download the ZIP once and extract DRE, BPA, BPP
        # To avoid re-downloading for every table, let's do a smart download.
        
        financials = {}
        
        try:
            # Download the main ZIP
            session = requests.Session()
            retry_strategy = requests.adapters.Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
            adapter = requests.adapters.HTTPAdapter(max_retries=retry_strategy)
            session.mount("https://", adapter)
            
            response = session.get(url_dre, timeout=60, verify=False) # It's the same ZIP for all
            response.raise_for_status()
            
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                # 1. DRE (Consolidated)
                dre_file = [f for f in z.namelist() if 'DRE_con' in f][0]
                with z.open(dre_file) as f:
                    df_dre = pd.read_csv(f, sep=';', encoding='ISO-8859-1')
                    
                # 2. BPA (Consolidated)
                bpa_file = [f for f in z.namelist() if 'BPA_con' in f][0]
                with z.open(bpa_file) as f:
                    df_bpa = pd.read_csv(f, sep=';', encoding='ISO-8859-1')
                    
                # 3. BPP (Consolidated)
                bpp_file = [f for f in z.namelist() if 'BPP_con' in f][0]
                with z.open(bpp_file) as f:
                    df_bpp = pd.read_csv(f, sep=';', encoding='ISO-8859-1')

            # Filter by CNPJ
            # CVM CNPJ column is usually 'CNPJ_CIA' formatted like '00.000.000/0000-00'
            # Let's try to match loosely
            
            def filter_by_cnpj(df, cnpj_input):
                # Normalize input and column
                clean_input = ''.join(filter(str.isdigit, cnpj_input))
                if 'CNPJ_CIA' in df.columns:
                    # Create a temporary clean column
                    df['CNPJ_CLEAN'] = df['CNPJ_CIA'].apply(lambda x: ''.join(filter(str.isdigit, str(x))))
                    return df[df['CNPJ_CLEAN'] == clean_input]
                return pd.DataFrame()

            df_dre_filtered = filter_by_cnpj(df_dre, cnpj)
            df_bpa_filtered = filter_by_cnpj(df_bpa, cnpj)
            df_bpp_filtered = filter_by_cnpj(df_bpp, cnpj)
            
            if df_dre_filtered.empty:
                print("CNPJ not found in DRE.")
                return {}

            # Extract specific accounts
            # We need to look at 'DS_CONTA' (Description) and 'VL_CONTA' (Value)
            # Usually we want the last available period in the file for that year.
            # DFP covers the full year usually.
            
            # Helper to get value
            def get_value(df, description_part):
                # Filter by description containing the text (case insensitive)
                # And usually we want the 'Último Exercício' or similar scale.
                # DFP CSVs have 'ORDEM_EXERC' -> 'ÚLTIMO'.
                
                subset = df[df['ORDEM_EXERC'] == 'ÚLTIMO']
                subset = subset[subset['DS_CONTA'].str.contains(description_part, case=False, na=False)]
                
                if not subset.empty:
                    row = subset.iloc[0]
                    val = row['VL_CONTA']
                    
                    # Check for scale
                    scale = str(row.get('ESCALA_MOEDA', '')).upper()
                    if 'MIL' in scale:
                        val *= 1000
                    elif 'MILH' in scale: # Milhões (rare in CVM CSV but possible)
                        val *= 1000000
                        
                    return val
                return None

            financials['receita_liquida'] = get_value(df_dre_filtered, "Receita de Venda")
            financials['lucro_liquido'] = get_value(df_dre_filtered, "Lucro/Prejuízo Consolidado do Período")
            financials['ebitda'] = get_value(df_dre_filtered, "EBITDA") # Sometimes explicit, sometimes not.
            
            # If EBITDA not found, try to calculate? For now, just try to find.
            # CVM DFP might not have "EBITDA" explicit line in standard DRE. 
            # It's often in "Outras Informações" or not present.
            
            financials['ativo_total'] = get_value(df_bpa_filtered, "Ativo Total")
            financials['patrimonio_liquido'] = get_value(df_bpp_filtered, "Patrimônio Líquido Consolidado")
            
            # Normalize (CVM values are usually full numbers, no need to multiply by million unless specified)
            # They are standard floats/ints.
            
            return financials

        except Exception as e:
            print(f"Error processing FNET: {e}")
            return {}
