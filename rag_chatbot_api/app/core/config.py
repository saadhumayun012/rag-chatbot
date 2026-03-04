from pydantic_settings import BaseSettings, SettingsConfigDict

class Setting(BaseSettings):
    base_url: str
    api_key: str
    qdrant_url: str
    qdrant_collection_name: str
    embedding_model: str
    llm_model: str
    chunk_size: int
    chunk_overlap: int

    model_config = SettingsConfigDict(env_file=".env")

settings = Setting() # type: ignore