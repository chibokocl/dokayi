from pydantic_settings import BaseSettings
from typing import Optional
from pydantic import Field


class Settings(BaseSettings):
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    gemini_api_key: Optional[str] = Field(default=None, alias="GEMINI_API_KEY")
    
    class Config:
        env_file = ".env"


settings = Settings()
