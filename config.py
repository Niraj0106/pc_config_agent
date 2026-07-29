import os
from dataclasses import dataclass

@dataclass
class Config:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gpt-4o-mini")
    TEMPERATURE: float = 0.2
    MAX_RETRIES: int = 3
    TIMEOUT: int = 30
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    DATASET_PATH: str = os.getenv("DATASET_PATH", "./data")