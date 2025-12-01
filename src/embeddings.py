import os
from typing import List
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class EmbeddingGenerator:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables.")
        self.client = OpenAI(api_key=api_key)
        self.model = "text-embedding-3-large"

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generates embeddings for a list of texts using OpenAI API.
        """
        print(f"Generating embeddings for {len(texts)} chunks...")
        try:
            # OpenAI handles batching, but for very large lists we might need manual batching.
            # For this prototype (70 pages), it should be fine in one go or small batches.
            # Let's do batches of 100 to be safe.
            embeddings = []
            batch_size = 100
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i : i + batch_size]
                response = self.client.embeddings.create(
                    input=batch,
                    model=self.model
                )
                batch_embeddings = [data.embedding for data in response.data]
                embeddings.extend(batch_embeddings)
                print(f"Processed batch {i // batch_size + 1}")
                
            return embeddings
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            raise e
