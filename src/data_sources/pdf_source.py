import os
import sys
from typing import Dict, Any

# Add src to path to reuse existing modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from src.pdf_loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import EmbeddingGenerator
from src.vectorstore import VectorStore
from src.validator import DataValidator

class PDFSource:
    def __init__(self):
        self.embedder = EmbeddingGenerator()
        self.vector_store = VectorStore()
        self.validator = DataValidator()
        
    def extract_financials(self, pdf_path: str, expected_fields: list) -> Dict[str, Any]:
        """
        Extracts specific financial fields from the PDF using RAG.
        This is a fallback method.
        """
        print(f"FALLBACK: Extracting data from PDF {pdf_path}...")
        
        if not os.path.exists(pdf_path):
            print("PDF not found.")
            return {}
            
        # 1. Load & Chunk
        documents = load_pdf(pdf_path)
        chunks = chunk_text(documents)
        
        # 2. Embed & Index
        texts = [c['content'] for c in chunks]
        embeddings = self.embedder.generate_embeddings(texts)
        self.vector_store.add_documents(chunks, embeddings)
        
        # 3. Retrieve & Extract
        extracted_data = {}
        
        # We construct a dummy "expected_data" dict just to reuse the validator's logic
        # or we can ask specific questions.
        # Let's ask specific questions for each field.
        
        for field in expected_fields:
            # Create a query
            query = f"Qual é o valor de {field} no período?"
            query_vec = self.embedder.generate_embeddings([query])[0]
            results = self.vector_store.search(query_vec, k=5)
            
            # Use validator's answer_question or a new extraction method
            # Let's use the validator's validate method logic but adapted.
            # Actually, the validator's `validate` method expects "expected_data".
            # Here we don't have expected data, we want to FIND it.
            # So we should use a "Question Answering" approach.
            
            answer = self.validator.answer_question(results, query)
            extracted_data[field] = answer
            
        return extracted_data
