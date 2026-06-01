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

    # Okruženje: "dev" uključuje debug logging i Swagger UI.
    ENV: str = "dev"

    # Connection string za bazu. Format:
    # postgresql+asyncpg://<user>:<pass>@<host>:<port>/<db_name>
    DATABASE_URL: str = (
        "postgresql+asyncpg://movies_user:movies_pass@localhost:5432/movies_db"
    )

    # JWT (JSON Web Token) konfiguracija — koristi se od predavanja 3.
    # Secret MORA biti promijenjen u produkciji!
    JWT_SECRET: str = "change-me-in-production"
    JWT_ISSUER: str = "sit-unizd"

    # CORS_ORIGINS: comma-separated lista dopuštenih origina.
    # Prazno → fallback na dev lokalne URL-ove (vidi main.py).
    CORS_ORIGINS: str = ""

    @property
    def cors_origins_list(self) -> list[str]:
        if self.CORS_ORIGINS.strip():
            return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]
        return ["http://127.0.0.1:5173", "http://localhost:5173"]

    # model_config govori Pydanticu ODAKLE čitati env varijable.
    # env_file=".env" znači: traži .env datoteku u working directoriju.

    model_config = {
        "env_file": "../.env",  # ako ne nađemo varijable u sustavu, tražimo ih u .env
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


# instanca klase Settings, koristi se u ostatku aplikacije (npr. settings.ENV)
settings = Settings()
print(f"DEBUG: Spajam se na: {settings.DATABASE_URL}")
