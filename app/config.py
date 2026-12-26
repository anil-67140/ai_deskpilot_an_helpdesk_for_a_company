from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    llm_api_key: str = ""
    llm_model: str = "groq/openai/gpt-oss-20b"
    fallback_model: str = ""
    fallback_api_key: str = ""
    qdrant_path: str = "qdrant_data"
    collection: str = "it_guides"
    secret_key: str = ""
    employee_password: str = ""
    admin_password: str = ""
    database_url: str = "sqlite:///deskpilot.db"
    redis_url: str = ""
    checkpoint_path: str = "checkpoints.db"

settings = Settings()
