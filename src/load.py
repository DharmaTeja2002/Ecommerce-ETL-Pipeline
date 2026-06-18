# src/load.py
import asyncpg
import polars as pl
from src.config import settings

class DataLoader:
    """
    Handles asynchronous loading of transformed data into PostgreSQL.
    """
    def __init__(self):
        self.db_url = settings.database_url

    async def create_table_if_not_exists(self, conn: asyncpg.Connection):
        """Creates the products table (drops existing one to avoid schema mismatch)."""
        query = """
        DROP TABLE IF EXISTS products;
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            price NUMERIC(10, 2) NOT NULL,
            description TEXT,
            category TEXT,
            image TEXT,
            rating_score NUMERIC(3, 1),
            rating_count INTEGER
        );
        """
        await conn.execute(query)

    async def load_products(self, df: pl.DataFrame):
        """
        Connects to PostgreSQL and bulk inserts the Polars DataFrame.
        """
        print(f"[*] Connecting to database {settings.DB_NAME}...")
        
        # Connect to PostgreSQL using kwargs to avoid password special character issues
        conn = await asyncpg.connect(
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            database=settings.DB_NAME
        )
        
        try:
            # Ensure the table exists before we try to insert data
            await self.create_table_if_not_exists(conn)
            
            # Convert Polars DataFrame to a list of tuples for asyncpg bulk insert
            # We use iter_rows() instead of to_numpy() to avoid needing Numpy!
            records = [tuple(row) for row in df.iter_rows()]
            
            print(f"[*] Bulk inserting {len(records)} records into PostgreSQL...")
            
            # Upsert logic: If the product already exists, just update its price and ratings
            query = """
                INSERT INTO products (product_id, title, price, description, category, image, rating_score, rating_count)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                ON CONFLICT (product_id) DO UPDATE SET
                    price = EXCLUDED.price,
                    rating_score = EXCLUDED.rating_score,
                    rating_count = EXCLUDED.rating_count;
            """
            
            # executemany performs a massive bulk insert in milliseconds
            await conn.executemany(query, records)
            print("[+] Successfully loaded data into PostgreSQL!")
            
        except Exception as e:
            print(f"[-] Database Error: {e}")
            raise
        finally:
            # Always close the connection
            await conn.close()
