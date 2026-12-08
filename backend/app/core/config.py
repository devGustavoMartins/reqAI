import os
from pydantic_settings import BaseSettings, SettingsConfigDict

os.environ.setdefault('OTEL_SDK_DISABLED', 'true')
os.environ.setdefault('CREWAI_TELEMETRY_ENABLED', 'false')
os.environ.setdefault('LITELLM_LOCAL_MODEL_COST_MAP', 'true')

class Settings(BaseSettings):
    groq_api_key: str = ''
    groq_model: str = 'groq/openai/gpt-oss-20b'
    database_url: str = 'sqlite:///./reqai.db'
    request_timeout: int = 90
    analysis_timeout: int = 600
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

settings = Settings()
