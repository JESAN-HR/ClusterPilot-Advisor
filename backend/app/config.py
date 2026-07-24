from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ClusterPilot Advisor"
    api_prefix: str = "/api"

    database_url: str = "sqlite:///./clusterpilot.db"

    jwt_secret: str = "change_me_for_production"
    jwt_algorithm: str = "HS256"
    token_expire_minutes: int = 120

    random_state: int = 42
    history_rows: int = 3000


settings = Settings()
