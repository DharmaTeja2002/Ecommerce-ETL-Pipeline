import asyncio
import asyncpg
from src.config import settings

async def create_db():
    print("[*] Connecting to default postgres database...")
    conn = await asyncpg.connect(
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database='postgres'
    )
    try:
        await conn.execute('CREATE DATABASE ecommerce_db')
        print("[+] Database ecommerce_db created successfully!")
    except asyncpg.exceptions.DuplicateDatabaseError:
        print("[+] Database already exists.")
    except Exception as e:
        print(f"[-] Failed to create database: {e}")
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(create_db())
