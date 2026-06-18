# src/transform.py
import polars as pl
from typing import List, Dict, Any

class DataTransformer:
    """
    Handles data cleaning, normalization, and transformation using Polars.
    """
    def transform_products(self, raw_data: List[Dict[str, Any]]) -> pl.DataFrame:
        """
        Converts raw JSON into a cleaned Polars DataFrame.
        """
        print("[*] Starting data transformation with Polars...")
        
        # 1. Load the raw JSON list into a blazing-fast Polars DataFrame
        df = pl.DataFrame(raw_data)
        
        # 2. The 'rating' column contains nested JSON. We flatten it instantly:
        df = df.unnest("rating")
        
        # 3. Rename columns to follow strict SQL naming conventions
        df = df.rename({
            "id": "product_id",
            "rate": "rating_score",
            "count": "rating_count"
        })
        
        # 4. Data cleaning: Convert categories to Title Case 
        # and explicitly ensure prices are float numbers
        df = df.with_columns([
            pl.col("category").str.to_titlecase(),
            pl.col("price").cast(pl.Float64)
        ])
        
        print(f"[+] Transformation complete. Cleaned {df.height} rows.")
        return df

# Quick local test block to ensure it works
if __name__ == "__main__":
    from src.extract import DataExtractor
    import asyncio
    
    async def test_transform():
        # Step 1: Extract
        extractor = DataExtractor()
        raw_data = await extractor.fetch_products()
        
        # Step 2: Transform
        transformer = DataTransformer()
        clean_df = transformer.transform_products(raw_data)
        
        # Print the first 5 rows of our beautifully cleaned data
        print("\nCleaned Polars DataFrame:")
        print(clean_df.head(5))

    asyncio.run(test_transform())
