from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "rPPG Wellness API"
    api_prefix: str = "/api"
    debug: bool = False

    database_url: str = "sqlite:///./app.db"

    jwt_secret_key: str = "change-me-in-prod"
    jwt_algorithm: str = "HS256"
    access_token_exp_minutes: int = 15
    refresh_token_exp_days: int = 7

    cors_origins: str = "http://localhost:3000"
    ws_result_interval_frames: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
