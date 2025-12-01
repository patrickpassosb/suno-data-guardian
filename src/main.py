import os
import json
import sys
import argparse
from dotenv import load_dotenv

# Add src to path if needed
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.cvm_downloader import CVMDownloader
from src.pdf_loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import EmbeddingGenerator
from src.vectorstore import VectorStore
from src.validator import DataValidator

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Suno Data Guardian CLI")
    parser.add_argument("--company", type=str, default="Klabin", help="Company name")
    parser.add_argument("--year", type=int, default=2023, help="Year of the document")
    parser.add_argument("--pdf", type=str, help="Path to local PDF (optional)")
    args = parser.parse_args()

    # 1. Get PDF
    pdf_path = args.pdf
    if not pdf_path:
        print(f"--- 1. Downloading PDF for {args.company} ({args.year}) ---")
        downloader = CVMDownloader()
        df = downloader.download_cvm_csv(args.year)
        if df.empty:
            print("Failed to download CVM data.")
            return
            
        url = downloader.find_company_pdf_url(df, args.company)
        if url:
            pdf_path = downloader.download_pdf(url, args.company, args.year)
        else:
            print("PDF URL not found.")
            # Fallback to local docs if exists
            local_fallback = os.path.join("docs", "klabin-balanco.pdf")
            if args.company == "Klabin" and os.path.exists(local_fallback):
                print(f"Using local fallback: {local_fallback}")
                pdf_path = local_fallback
            else:
                return

    if not pdf_path or not os.path.exists(pdf_path):
        print(f"Error: PDF not found at {pdf_path}")
        return

    # 2. Load and Chunk
    print(f"\n--- 2. Processing PDF: {pdf_path} ---")
    documents = load_pdf(pdf_path)
    chunks = chunk_text(documents)
    
    # 3. Embeddings and Indexing
    print("\n--- 3. Generating Embeddings & Indexing ---")
    embedder = EmbeddingGenerator()
    vector_store = VectorStore()
    
    texts = [c['content'] for c in chunks]
    embeddings = embedder.generate_embeddings(texts)
    vector_store.add_documents(chunks, embeddings)
    
    # 4. Define Expected Data
    print("\n--- 4. Preparing Validation ---")
    # In a real CLI, this might come from a file argument
    expected_data = {
        "receita_liquida": "R$ 4.963 milhões",
        "lucro_liquido": "Prejuízo de R$ 19 milhões",
        "patrimonio_liquido": "R$ 8.000 milhões",
        "ebitda": "R$ 1.652 milhões"
    }
    
    # 5. Retrieve Context
    print("Retrieving relevant context...")
    relevant_chunks = []
    for key in expected_data.keys():
        query_vec = embedder.generate_embeddings([key])[0]
        results = vector_store.search(query_vec, k=3)
        relevant_chunks.extend(results)

    # 6. Validate
    print("\n--- 5. Running Validation with LLM ---")
    validator = DataValidator()
    report = validator.validate(relevant_chunks, expected_data)
    
    print("\n--- 6. Final Report ---")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    
    # Save report
    with open("validation_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("\nReport saved to validation_report.json")

if __name__ == "__main__":
    main()
