from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./crm.db"
    GEMINI_API_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
