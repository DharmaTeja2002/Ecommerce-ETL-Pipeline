# 🚀 E-Commerce ETL Data Pipeline

```mermaid
graph LR
    A[Public REST API] -->|Async Fetch| B(Extract Layer)
    B -->|Raw JSON| C{Transform Layer}
    C -->|Flatten & Clean| D(Load Layer)
    D -->|Bulk Upsert| E[(PostgreSQL)]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
```

## 1. The Problem We Solved
Before training Machine Learning models or building intelligent applications, you need clean data. In an e-commerce environment, product catalogs (prices, inventory, ratings) change every minute. Downloading static CSV files manually is an anti-pattern. 

We needed to build an automated, fault-tolerant engine that could pull live, highly nested JSON data from external web sources, clean it, and load it securely into a relational database without causing duplicate data crashes if the script runs multiple times a day.

## 2. How We Solved It
We built an asynchronous, object-oriented **ETL (Extract, Transform, Load)** pipeline. 
The script uses non-blocking network calls to pull the catalog, pipes it into a hyper-fast data processing engine to flatten nested JSON dictionaries, and uses bulk SQL execution to insert the data into PostgreSQL using an Idempotent Upsert strategy (`ON CONFLICT DO UPDATE`).

## 3. Tech Stack & Engineering Justification

| Technology | Why we used it | Why we avoided the alternatives |
| :--- | :--- | :--- |
| **`httpx` & `asyncio`** | Allows non-blocking, asynchronous network requests. | We avoided the classic `requests` library because it blocks the main thread. In a real-world scenario pulling from 100 APIs, synchronous code is too slow. |
| **`Polars`** | Lightning-fast, Rust-based dataframe library. Instantly un-nests nested JSON dictionaries. | We avoided `Pandas` because Polars is significantly faster, multithreaded by default, and doesn't rely on massive C/Fortran compilers (like Numpy) which often break on bleeding-edge Python versions (like Python 3.13). |
| **`PostgreSQL` + `asyncpg`** | The industry standard relational DB, paired with the fastest async database driver available for Python. | We avoided `SQLite` because it isn't production-grade for massive parallel inserts. We avoided `psycopg2` because it doesn't natively support Python's modern `async/await` loop as efficiently as `asyncpg`. |
| **`Pydantic v2`** | Enforces strict type validation on environment variables. | We avoided standard `os.getenv()` because if a database password or port is missing/wrong, Pydantic throws a loud error before the script even starts, preventing silent pipeline corruption. |

## 4. Execution Process & File Structure

The project follows a strict, modular Object-Oriented design. Here is exactly what each file holds:

```text
ecommerce-etl-pipeline/
├── src/
│   ├── config.py       # Pydantic Settings: Validates and loads secrets from .env
│   ├── extract.py      # DataExtractor Class: Handles HTTPX async network calls
│   ├── transform.py    # DataTransformer Class: Polars logic for cleaning and flattening
│   └── load.py         # DataLoader Class: Postgres schema creation and bulk Upserts
├── .env.example        # Template for environment variables (Passwords hidden)
├── main.py             # Orchestrator: Chains Extract -> Transform -> Load
└── pyproject.toml      # Poetry Dependency Management (Optional)
```

## 5. Local Setup Instructions

**1. Clone the repository and setup the environment:**
```bash
python -m venv venv
# Activate the environment
.\venv\Scripts\activate
# Install dependencies
python -m pip install httpx polars pydantic pydantic-settings asyncpg python-dotenv
```

**2. Configure your environment variables:**
Create a `.env` file in the root directory. Do NOT commit this file to version control. Use the format below:
```env
DB_USER=postgres
DB_PASSWORD=your_secure_password_here
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=ecommerce_db
API_URL=https://fakestoreapi.com/products
```

**3. Run the pipeline:**
Ensure your PostgreSQL database `ecommerce_db` is created, then run the orchestrator:
```bash
python main.py
```
