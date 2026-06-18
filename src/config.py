# src/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    API_URL: str

    model_config = SettingsConfigDict(env_file=".env")

    @property
    def database_url(self) -> str:
        # We use postgresql for asyncpg
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

# Instantiate the settings so we can import it anywhere
settings = Settings()
