from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    llm_provider: str = os.getenv("LLM_PROVIDER", "mock").lower()
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
    db_path: str = os.getenv("AQIP_DB_PATH", "artifacts/aqip.db")
    selenium_command: str = os.getenv("SELENIUM_COMMAND", "")
    playwright_command: str = os.getenv("PLAYWRIGHT_COMMAND", "")

settings = Settings()
