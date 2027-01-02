from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")
    app_name: str = "AdOpt-RAG"
    api_base_url: str = "http://127.0.0.1:8000"
    dataset_path: Path = ROOT / "data/processed/electronics_catalogue.parquet"
    chroma_path: Path = ROOT / "vector_store/chroma"
    collection_name: str = "adopt_products"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    llm_model: str = "Qwen/Qwen2.5-3B-Instruct"
    device: str = "auto"
    enable_llm: bool = True
    load_in_4bit: bool = True
    max_new_tokens: int = 300
    max_history_messages: int = 10

    def path(self, value: Path) -> Path:
        return value if value.is_absolute() else ROOT / value

@lru_cache
def get_settings():
    return Settings()
