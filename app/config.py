from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE)

    host: str
    port: int

    database_url: str
    database_name: str
    database_user: str
    database_password: str
    database_schema: str

    docker_host: str
    llm_base_url: str
    llm_model: str


settings = Settings()
