# main.py
import asyncio
from src.extract import DataExtractor
from src.transform import DataTransformer
from src.load import DataLoader

async def run_pipeline():
    """
    The orchestrator function that runs Extract, Transform, and Load in sequence.
    """
    print("=========================================")
    print("[*] Starting E-Commerce ETL Pipeline...")
    print("=========================================\n")
    
    try:
        # Phase 1: Extract (Fetch from API)
        extractor = DataExtractor()
        raw_data = await extractor.fetch_products()
        
        # Phase 2: Transform (Clean with Polars)
        transformer = DataTransformer()
        clean_df = transformer.transform_products(raw_data)
        
        # Phase 3: Load (Insert into PostgreSQL)
        loader = DataLoader()
        await loader.load_products(clean_df)
        
        print("\n=========================================")
        print("[+] ETL Pipeline Completed Successfully!")
        print("=========================================")
        
    except Exception as e:
        print("\n[-] Pipeline Failed!")
        print(f"Error: {e}")

if __name__ == "__main__":
    # Start the async event loop
    asyncio.run(run_pipeline())
