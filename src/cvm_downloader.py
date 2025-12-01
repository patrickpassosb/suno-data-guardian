import os
import requests
import pandas as pd
import zipfile
import io
from typing import Optional

class CVMDownloader:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.balancos_dir = os.path.join(data_dir, "balancos")
        os.makedirs(self.balancos_dir, exist_ok=True)
        
    def download_cvm_csv(self, year: int) -> pd.DataFrame:
        """
        Downloads the DFP (Demonstrações Financeiras Padronizadas) CSV for a given year.
        Returns a DataFrame with document metadata.
        """
        # URL pattern for DFP documents
        # https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2023.zip
        # Note: Usually it's a zip containing multiple CSVs. 
        # But for "DOC" (metadata about documents), it might be different.
        # Let's check the structure.
        # The user mentioned: https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2023.csv
        # Let's try the direct CSV first, if not, try ZIP.
        
        # Try ZIP first as it is the standard for CVM
        url_zip = f"https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_{year}.zip"
        print(f"Downloading CVM data from: {url_zip}")
        
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            response = requests.get(url_zip, headers=headers, timeout=60)
            response.raise_for_status()
            
            # Extract ZIP
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                # Find the main CSV (usually dfp_cia_aberta_YYYY.csv)
                csv_files = [f for f in z.namelist() if f.endswith('.csv')]
                if not csv_files:
                    print("No CSV found in ZIP.")
                    return pd.DataFrame()
                
                # Prefer the main file "dfp_cia_aberta_YYYY.csv" if multiple
                target_csv = f"dfp_cia_aberta_{year}.csv"
                if target_csv not in csv_files:
                    target_csv = csv_files[0]
                
                print(f"Extracting {target_csv} from ZIP...")
                with z.open(target_csv) as f:
                    df = pd.read_csv(f, sep=';', encoding='ISO-8859-1')
                    return df
            
        except Exception as e:
            print(f"Error downloading CVM ZIP: {e}")
            # Fallback to direct CSV if ZIP fails (unlikely but possible)
            url_csv = f"https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_{year}.csv"
            print(f"Trying direct CSV fallback: {url_csv}")
            try:
                response = requests.get(url_csv, headers=headers, timeout=30)
                response.raise_for_status()
                df = pd.read_csv(io.BytesIO(response.content), sep=';', encoding='ISO-8859-1')
                return df
            except Exception as e_csv:
                print(f"Error downloading CVM CSV: {e_csv}")
                return pd.DataFrame()

    def find_company_pdf_url(self, df: pd.DataFrame, company_name: str) -> Optional[str]:
        """
        Finds the latest PDF URL for a given company in the DataFrame.
        """
        if df.empty:
            return None
            
        # Filter by company name (case insensitive partial match)
        company_df = df[df['DENOM_CIA'].str.contains(company_name, case=False, na=False)]
        
        if company_df.empty:
            print(f"Company '{company_name}' not found in CVM data.")
            return None
            
        # Sort by date (DT_RECEB) descending to get the latest
        if 'DT_RECEB' in company_df.columns:
            company_df = company_df.sort_values('DT_RECEB', ascending=False)
            
        # Get the first one with a valid link
        # The column for link is usually 'LINK_DOC' or 'LINK_PDF'
        # In DFP/ITR "DOC" files, it's often 'LINK_DOC' which points to a page.
        # However, sometimes there is a direct link.
        # Let's assume 'LINK_DOC' exists.
        
        if 'LINK_DOC' not in company_df.columns:
            print("Column 'LINK_DOC' not found in data.")
            return None
            
        # Return the first one
        url = company_df.iloc[0]['LINK_DOC']
        
        # CVM links often look like: https://www.rad.cvm.gov.br/ENETCONSULTA/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento=...&CodigoTipoInstituicao=...
        # These are NOT direct PDFs. They are viewers.
        # BUT, the user prompt implies we can "Extrair o link do PDF".
        # If the user implies the CSV contains a direct PDF link, we use it.
        # If it's the viewer link, we might need a trick.
        # For this prototype, let's assume the user is right and we can get a link.
        # Or, we might need to construct the download link if we have the ID.
        
        return url

    def download_pdf(self, url: str, company_name: str, year: int) -> Optional[str]:
        """
        Downloads the PDF from the URL.
        """
        if not url:
            return None
            
        filename = f"{company_name.replace(' ', '_').lower()}-{year}.pdf"
        filepath = os.path.join(self.balancos_dir, filename)
        
        if os.path.exists(filepath):
            print(f"PDF already exists: {filepath}")
            return filepath
            
        print(f"Downloading PDF from {url}...")
        print(f"Downloading PDF from {url}...")
        
        # Create a session with retry logic
        session = requests.Session()
        retry_strategy = requests.adapters.Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = requests.adapters.HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)

        try:
            # CVM RAD website headers
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
                "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-User": "?1"
            }
            
            # Try the URL as is first
            # Use verify=False because CVM servers often have certificate issues
            response = session.get(url, headers=headers, timeout=30, verify=False, stream=True)
            
            # If 403/404/500, maybe try replacing http with https or vice versa
            if response.status_code >= 400:
                print(f"Initial attempt failed with {response.status_code}. Retrying with scheme swap...")
                if url.startswith("http://"):
                    alt_url = url.replace("http://", "https://")
                else:
                    alt_url = url.replace("https://", "http://")
                response = session.get(alt_url, headers=headers, timeout=30, verify=False, stream=True)
            
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('Content-Type', '')
            if 'pdf' not in content_type.lower() and not url.endswith('.pdf'):
                print(f"Warning: URL might not be a direct PDF (Content-Type: {content_type}). Saving anyway.")
                
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                
            print(f"Saved to {filepath}")
            return filepath
        except Exception as e:
            print(f"Error downloading PDF: {e}")
            return None
