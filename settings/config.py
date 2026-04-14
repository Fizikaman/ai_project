from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    ollama_model: str
    ollama_embedding_model: str
    ollama_base_url: str
    docs_dir: str
    log_level: str
    database_url: str


settings = Settings()
