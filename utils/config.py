import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
class Config:
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq").lower()
    MODEL_NAME: str = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
    GROQ_API_KEY: str | None = os.getenv("GROQ_API_KEY")
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    SQLITE_DB_PATH: str = os.getenv("SQLITE_DB_PATH", "database/memory.db")
    VECTOR_STORE: str = os.getenv("VECTOR_STORE", "faiss")
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    KNOWLEDGE_BASE_DIR: Path = BASE_DIR / "knowledge_base"
    LOGS_DIR: Path = BASE_DIR / "logs"
    DATABASE_DIR: Path = BASE_DIR / "database"
    @classmethod
    def validate(cls) -> None:
        provider = cls.LLM_PROVIDER
        if provider == "groq" and not cls.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is required when LLM_PROVIDER is 'groq'. "
                "Get a free key at https://console.groq.com"
            )
        if provider == "openai" and not cls.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY is required when LLM_PROVIDER is 'openai'."
            )
        if provider == "gemini" and not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is required when LLM_PROVIDER is 'gemini'."
            )