from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = Field("postgresql://insight:insight@localhost:5542/insighthub", alias="DATABASE_URL")
    redis_url: str = Field("redis://localhost:6380/0", alias="REDIS_URL")
    kafka_bootstrap_servers: str = Field("localhost:9192", alias="KAFKA_BOOTSTRAP_SERVERS")
    opensearch_url: str = Field("http://localhost:9200", alias="OPENSEARCH_URL")


@lru_cache
def get_settings() -> Settings:
    return Settings()

