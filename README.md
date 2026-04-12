#   Name

Sustav za 
Projekt za kolegij **Razvoj web aplikacija** — SIT UNIZD.

---

## Tehnologije

| Sloj     | Stack                                  |
|----------|----------------------------------------|
| Backend  | Python 3.11+, FastAPI, SQLAlchemy 2.0  |
| Baza     | PostgreSQL 16 (Docker Compose)         |
| Frontend | Vue 3, Pinia, Vue Router (dolazi P7+)  |
| Auth     | JWT (access + refresh tokeni)          |

---

## Preduvjeti

Prije pokretanja projekta trebate imati instalirano:

- **Python** ≥ 3.11 — [python.org/downloads](https://www.python.org/downloads/)
- **Docker Desktop** — [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
- **Git** — [git-scm.com](https://git-scm.com/)
- (Za frontend, od predavanja 7) **Node.js** ≥ 18

---

## Brzo pokretanje

### 1. Kloniraj repo i kopiraj env varijable

```bash
git clone <url>
cd <repo>

# Linux/macOS:
cp .env.example .env

# Windows (PowerShell):
Copy-Item .env.example .env
```

### 2. Pokreni PostgreSQL bazu

```bash
docker compose up -d db
```

Provjera da baza radi:
```bash
docker compose ps
# Status treba biti "healthy"
```

### 3. Pokreni backend (FastAPI)

```bash
cd api

# Kreiraj virtualno okruženje (jednom):
python -m venv .venv

# Aktiviraj ga:
# Linux/macOS:         source .venv/bin/activate
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# Windows cmd:         .venv\Scripts\activate.bat

# Instaliraj zavisnosti:
pip install -r requirements.txt

# Pokreni dev server:
uvicorn app.main:app --reload
```

### 4. Provjera

- Health check: http://127.0.0.1:8000/health → `{"status": "ok"}`
- Swagger UI:   http://127.0.0.1:8000/docs

---

## Struktura projekta

```
repo/
├── api/                      # FastAPI backend
│   ├── app/
│   │   ├── main.py           # App factory — sastavlja aplikaciju
│   │   ├── core/             # Infrastruktura (config, errors, logging)
│   │   │   ├── config.py     # Pydantic Settings — čita env varijable
│   │   │   ├── errors.py     # AppError + globalni exception handler
│   │   │   ├── logging.py    # Konfiguracija logiranja
│   │   │   └── deps.py       # FastAPI dependencije (DB session, auth)
│   │   ├── routers/          # HTTP sloj — tanki routeri
│   │   ├── services/         # Poslovna logika (pravila, validacija)
│   │   ├── repositories/     # DB upiti (SQL, transakcije)
│   │   ├── models/           # SQLAlchemy ORM modeli (tablice)
│   │   └── schemas/          # Pydantic DTO-ovi (ulaz/izlaz API-ja)
│   ├── tests/
│   ├── requirements.txt
│   └── pyproject.toml
├── web/                      # Vue frontend (od predavanja 7)
├── docker-compose.yml        # PostgreSQL u kontejneru
├── .env.example              # Primjer env varijabli (IDE U GIT)
├── .gitignore
└── README.md
```

---

## Slojevi backend arhitekture