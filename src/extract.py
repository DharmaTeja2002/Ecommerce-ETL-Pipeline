# src/extract.py
import asyncio
import httpx
from typing import List, Dict, Any
from src.config import settings

class DataExtractor:
    """
    Handles asynchronous extraction of data from external APIs.
    """
    def __init__(self):
        self.api_url = settings.API_URL

    async def fetch_products(self) -> List[Dict[str, Any]]:
        """
        Fetches the product catalog from the FakeStore API asynchronously.
        """
        print(f"[*] Extracting data from {self.api_url} ...")
        
        # Using httpx.AsyncClient for non-blocking network requests
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.api_url, timeout=10.0)
                response.raise_for_status() # Raise exception for 4xx/5xx errors
                
                data = response.json()
                print(f"[+] Successfully extracted {len(data)} products.")
                return data
                
            except httpx.HTTPStatusError as exc:
                print(f"[-] HTTP error occurred: {exc.response.status_code} - {exc.response.text}")
                raise
            except httpx.RequestError as exc:
                print(f"[-] Network error occurred while requesting {exc.request.url!r}: {exc}")
                raise

# Quick local test block to ensure it works
if __name__ == "__main__":
    extractor = DataExtractor()
    data = asyncio.run(extractor.fetch_products())
    
    # Print the first product just to verify
    if data:
        print("\nSample Product Data:")
        print(data[0])
