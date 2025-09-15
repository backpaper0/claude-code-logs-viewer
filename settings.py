from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    projects_dir: Path = Path.home() / ".claude" / "projects"


settings = Settings()
