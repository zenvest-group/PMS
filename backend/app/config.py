import os
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = "channel-manager"

    # Database
    postgres_host: str = Field(default="postgres")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="channel_manager")
    postgres_user: str = Field(default="cm_user")
    postgres_password: str = Field(default="cm_password")

    # Redis
    redis_host: str = Field(default="redis")
    redis_port: int = Field(default=6379)
    redis_db: int = Field(default=0)

    # Booking API
    booking_base_url: str = Field(default="https://distribution-xml.booking.com")
    booking_api_key: str = Field(default="changeme")
    booking_api_secret: str = Field(default="changeme")

    # Airbnb (placeholder)
    airbnb_base_url: str = Field(default="https://api.airbnb.com")
    airbnb_api_key: str = Field(default="changeme")
    airbnb_api_secret: str = Field(default="changeme")

    # Rate limiting
    booking_rps_limit: int = Field(default=10)

    # Telegram logging
    telegram_bot_token: str = Field(default="")
    telegram_chat_id: str = Field(default="")

    # Misc
    environment: str = Field(default="production")

    class Config:
        env_prefix = "CM_"
        env_file = ".env"


settings = Settings()