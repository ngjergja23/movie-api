# =============================================================
#           Centralna konfiguracija aplikacije
# =============================================================
#
# koristi pydantic_settings za automatsko čitanje vrijednosti iz okruženja (.env):
# 1. iz sustava
# 2. iz .env datoteke
# 3. ↓ definirane zadane vrijednosti unutar klase Settings

from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    DATABASE_URL: str = "postgresql+asyncpg://pl_user:pl_pass@localhost:5432/pl_reg"

    ENV: str = "dev"

    model_config = {
        "env_file": ".env",  # ako ne nađemo varijable u sustavu, tražimo ih u .env file
        "env_file_encoding": "utf-8",
    }


settings = (
    Settings()
)  # instanca klase Settings, koristi se u ostatku aplikacije (npr. settings.ENV)
