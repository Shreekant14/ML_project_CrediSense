from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "CrediSense API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://credisense:change_this_local_password@localhost:5432/credisense"
    cors_origins: str = "http://localhost:5173"
    jwt_secret_key: str = "development-only-change-me"
    access_token_expire_minutes: int = 30
    bootstrap_admin_email: str | None = None
    bootstrap_admin_password: str | None = None
    bootstrap_admin_name: str = "CrediSense Administrator"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

settings = Settings()
