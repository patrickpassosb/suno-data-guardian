import os
import json
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class DataValidator:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o-mini"

    def validate_multi_source(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates the multi-source data structure with FINAL PRIORITY:
        Fundamentus > FNET > Yahoo > PDF
        """
        print("Validating multi-source data...")
        
        prompt = f"""
        Você é um auditor financeiro. Analise os seguintes dados financeiros coletados de múltiplas fontes.
        
        HIERARQUIA DE CONFIANÇA (do mais confiável ao menos):
        1. Fundamentus (fonte principal - HTML estático, extremamente confiável)
        2. FNET (CVM oficial - dados governamentais)
        3. Yahoo Finance (fonte internacional de mercado)
        4. PDF (fallback - extração manual)
        
        DADOS:
        {json.dumps(data, indent=2)}
        
        INSTRUÇÕES:
        1. Compare os valores de 'fundamentus', 'fnet', 'yahoo' e 'pdf' (se presente).
        2. Priorize SEMPRE o Fundamentus quando disponível e consistente.
        3. Use FNET como segunda opção se Fundamentus estiver ausente.
        4. Use Yahoo apenas como validação cruzada ou se as outras falharem.
        5. PDF deve ser usado apenas para resolver divergências críticas.
        6. Determine o valor mais confiável para cada campo.
        7. Atribua um nível de confiança (Alta, Média, Baixa).
        8. Explique a razão da escolha em Português do Brasil.
        
        FORMATO DE SAÍDA (APENAS JSON):
        {{
            "receita_liquida": {{ "valor_escolhido": "...", "fonte": "...", "confianca": "...", "razao": "..." }},
            "lucro_liquido": {{ ... }},
            ...
            "resumo_geral": "..."
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that outputs JSON in Portuguese."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error during validation: {e}")
            return {"error": str(e)}

    def answer_question(self, context_chunks: List[Dict[str, Any]], question: str) -> str:
        """
        Answers a specific question based on the context.
        """
        context_text = "\n\n".join([f"Page {c['chunk']['page']}: {c['chunk']['content']}" for c in context_chunks])
        
        prompt = f"""
        Answer the following question based on the provided document context.
        
        CONTEXT:
        {context_text}
        
        QUESTION:
        {question}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error answering question: {e}"
