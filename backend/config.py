from pydantic_settings import BaseSettings
from typing import Optional


class Config(BaseSettings):
    # MongoDB / Azure Cosmos DB
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB: str = "pixelnest"

    # JWT
    JWT_SECRET: str = "pixelnest-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080  # 7 days

    # Azure Blob Storage
    AZURE_STORAGE_CONNECTION_STRING: Optional[str] = None
    AZURE_BLOB_CONTAINER: str = "pixelnest-photos"
    AZURE_THUMB_CONTAINER: str = "pixelnest-thumbs"

    # Azure AI Vision
    AZURE_VISION_ENDPOINT: Optional[str] = None
    AZURE_VISION_KEY: Optional[str] = None

    # Azure Language (Sentiment)
    AZURE_LANGUAGE_ENDPOINT: Optional[str] = None
    AZURE_LANGUAGE_KEY: Optional[str] = None

    MAX_FILE_MB: int = 16

    class Config:
        env_file = ".env"


cfg = Config()
