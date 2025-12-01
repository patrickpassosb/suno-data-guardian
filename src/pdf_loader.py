import pdfplumber
from typing import List, Dict

def load_pdf(file_path: str) -> List[Dict[str, int | str]]:
    """
    Loads a PDF and extracts text from each page.
    Returns a list of dictionaries with 'page' number and 'content'.
    """
    print(f"Loading PDF from: {file_path}")
    documents = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    documents.append({
                        "page": i + 1,
                        "content": text
                    })
    except Exception as e:
        print(f"Error loading PDF: {e}")
        raise e
    
    print(f"Extracted {len(documents)} pages.")
    return documents
