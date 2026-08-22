from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Dayflow AI & Integration Hub"
    demo_mode: bool = True
    database_url: str = "sqlite:///./dayflow.db"

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "Dayflow HR <hr@dayflow.io>"

    slack_webhook_url: str = ""

    google_calendar_client_id: str = ""
    google_calendar_client_secret: str = ""

    hrms_core_base_url: str = "http://localhost:8000"
    hrms_core_api_key: str = "change-me"

    webhook_signing_secret: str = "dayflow-hackathon-secret"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
