from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str

    open_library_base_url: str = "https://openlibrary.org"
    open_library_timeout: float = 10.0
    open_library_user_agent: str = "BookBarn/0.1.0"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()