from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CAMPAIGN_OS_", extra="ignore")

    app_name: str = Field(default="Campaign OS")
    app_version: str = Field(default="0.1.0")
    environment: str = Field(default="local")


settings = Settings()
