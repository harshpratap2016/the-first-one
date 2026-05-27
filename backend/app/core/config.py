import os
from functools import lru_cache

from pydantic import Field, validator
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    mongodb_uri: str = Field(..., env="MONGODB_URI")
    mongodb_db_name: str = Field("harsh_apply", env="MONGODB_DB_NAME")
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(60, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    emergent_llm_key: str = Field(..., env="EMERGENT_LLM_KEY")

    @validator("mongodb_uri")
    def validate_mongo_uri(cls, value: str) -> str:
        if not value.startswith("mongodb"):
            raise ValueError("MONGODB_URI must be a valid MongoDB connection string")
        return value

    class Config:
        env_file = os.getenv("ENV_FILE", ".env")
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> AppSettings:
    return AppSettings()


settings = get_settings()
