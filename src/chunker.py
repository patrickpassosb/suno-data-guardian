from typing import List, Dict

def chunk_text(documents: List[Dict[str, int | str]], chunk_size: int = 2000, overlap: int = 200) -> List[Dict[str, int | str]]:
    """
    Splits documents into smaller chunks.
    Preserves page metadata.
    """
    chunks = []
    
    for doc in documents:
        text = doc['content']
        page_num = doc['page']
        
        # Simple character-based chunking for prototype speed
        # In production, token-based is better
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = min(start + chunk_size, text_len)
            chunk_content = text[start:end]
            
            chunks.append({
                "page": page_num,
                "content": chunk_content
            })
            
            if end == text_len:
                break
                
            start += (chunk_size - overlap)
            
    print(f"Created {len(chunks)} chunks from {len(documents)} pages.")
    return chunks
