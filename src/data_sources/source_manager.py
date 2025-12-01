from typing import Dict, Any, Optional
import pandas as pd
import numpy as np
from .fundamentus_source import FundamentusSource
from .fnet_source import FNETSource
from .yahoo_source import YahooSource
from .pdf_source import PDFSource

class SourceManager:
    def __init__(self):
        self.fundamentus = FundamentusSource()
        self.fnet = FNETSource()
        self.yahoo = YahooSource()
        self.pdf = PDFSource()
        
    def get_financials(self, cnpj: str, ticker: str, year: int, pdf_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Orchestrates data fetching with FINAL PRIORITY:
        1. Fundamentus (PRIMARY - HTML static, very reliable)
        2. FNET (SECONDARY - CVM official data)
        3. Yahoo Finance (TERTIARY - international data)
        4. PDF (FALLBACK ONLY)
        """
        result = {
            "fundamentus": {},
            "fnet": {},
            "yahoo": {},
            "pdf": {},
            "merged": {},
            "divergences": {},
            "confidence": {},
            "sources_used": []
        }
        
        # 1. Fetch Fundamentus (PRIMARY)
        try:
            result["fundamentus"] = self.fundamentus.get_financials(ticker)
            if result["fundamentus"]:
                result["sources_used"].append("Fundamentus")
        except Exception as e:
            print(f"Fundamentus Error: {e}")
            
        # 2. Fetch FNET (SECONDARY)
        try:
            result["fnet"] = self.fnet.get_financials(cnpj, year)
            if result["fnet"]:
                result["sources_used"].append("FNET")
        except Exception as e:
            print(f"FNET Error: {e}")
            
        # 3. Fetch Yahoo (TERTIARY)
        try:
            result["yahoo"] = self.yahoo.get_financials(ticker)
            if result["yahoo"]:
                result["sources_used"].append("Yahoo")
        except Exception as e:
            print(f"Yahoo Error: {e}")
            
        # 4. Compare & Merge logic
        # Priority: Fundamentus > FNET > Yahoo > PDF
        
        merged = {}
        divergences = {}
        confidence = {}
        
        # List of fields we care about
        fields = ["receita_liquida", "lucro_liquido", "ebitda", "patrimonio_liquido", "ativo_total"]
        
        needs_pdf_fallback = False
        
        for field in fields:
            val_fund = result["fundamentus"].get(field)
            val_fnet = result["fnet"].get(field)
            val_yahoo = result["yahoo"].get(field)
            
            final_val = None
            conf = "Baixa"
            
            # Priority logic: Fundamentus first
            if val_fund:
                final_val = val_fund
                conf = "Alta (Fundamentus)"
                
                # Check divergence with other sources
                if val_fnet:
                    try:
                        diff_fnet = abs((val_fund - val_fnet) / val_fund) if val_fund != 0 else 0
                        if diff_fnet > 0.05:
                            divergences[field] = divergences.get(field, {})
                            divergences[field]["fundamentus_vs_fnet"] = {"fund": val_fund, "fnet": val_fnet, "diff": diff_fnet}
                            needs_pdf_fallback = True
                            conf = "Média (Divergência Fund/FNET)"
                    except:
                        pass
                
                if val_yahoo:
                    try:
                        diff_yahoo = abs((val_fund - val_yahoo) / val_fund) if val_fund != 0 else 0
                        if diff_yahoo > 0.05:
                            divergences[field] = divergences.get(field, {})
                            divergences[field]["fundamentus_vs_yahoo"] = {"fund": val_fund, "yahoo": val_yahoo, "diff": diff_yahoo}
                            needs_pdf_fallback = True
                            if "Divergência" not in conf:
                                conf = "Média (Divergência Fund/Yahoo)"
                    except:
                        pass
                        
            elif val_fnet:
                # Fallback to FNET if Fundamentus missing
                final_val = val_fnet
                conf = "Média (FNET - Fund ausente)"
                
                if val_yahoo:
                    try:
                        diff = abs((val_fnet - val_yahoo) / val_fnet) if val_fnet != 0 else 0
                        if diff > 0.05:
                            divergences[field] = divergences.get(field, {})
                            divergences[field]["fnet_vs_yahoo"] = {"fnet": val_fnet, "yahoo": val_yahoo, "diff": diff}
                            needs_pdf_fallback = True
                            conf = "Média (Divergência FNET/Yahoo)"
                    except:
                        pass
                        
            elif val_yahoo:
                # Fallback to Yahoo if both Fundamentus and FNET missing
                final_val = val_yahoo
                conf = "Baixa (Apenas Yahoo)"
            else:
                # No data from any source
                needs_pdf_fallback = True
                conf = "Nenhuma"
                
            merged[field] = final_val
            confidence[field] = conf
            
        result["merged"] = merged
        result["divergences"] = divergences
        result["confidence"] = confidence
        
        # 5. PDF Fallback (ONLY if needed)
        if (needs_pdf_fallback or not result["fundamentus"]) and pdf_path:
            print("⚠️ Triggering PDF Fallback due to divergences or missing data...")
            try:
                # Only ask for missing or divergent fields
                target_fields = [k for k, v in merged.items() if v is None or k in divergences]
                if not target_fields and not result["fundamentus"]:
                    target_fields = fields
                    
                if target_fields:
                    pdf_data = self.pdf.extract_financials(pdf_path, target_fields)
                    result["pdf"] = pdf_data
                    result["sources_used"].append("PDF")
                    
                    # Update merged with PDF data if it was missing
                    for field, val in pdf_data.items():
                        if merged.get(field) is None:
                            merged[field] = val
                            confidence[field] = "Baixa (Extraído PDF)"
            except Exception as e:
                print(f"PDF Error: {e}")
                
        return result
