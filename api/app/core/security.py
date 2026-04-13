# =============================================================
# security.py — Hashiranje i verifikacija lozinki
# =============================================================
# Koristimo bcrypt direktno (ne passlib wrapper)
#
# bcrypt automatski generira salt i ugrađuje ga u hash,
# =============================================================
import bcrypt


def hash_password(plain: str) -> str:
    # gensalt() kreira unikatni salt za svaku lozinku [cite: 73]
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    # checkpw sigurno uspoređuje unesenu lozinku i hash iz baze [cite: 91]
    return bcrypt.checkpw(plain.encode(), hashed.encode())
