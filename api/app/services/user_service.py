from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.security import hash_password
from app.models.user import User
from app.repositories import user_repo
from app.schemas.user import UserCreate, UserUpdate


async def list_users(db: AsyncSession) -> list[User]:
    return await user_repo.get_all(db)


async def create_user(db: AsyncSession, schema: UserCreate) -> User:
    existing = await user_repo.get_by_email(db, schema.email)
    if existing:
        raise AppError("email_taken", "Korisnik s tim emailom već postoji", 409)

    user = User(
        email=schema.email,
        password_hash=hash_password(schema.password),
        role=schema.role,
    )
    return await user_repo.create(db, user)


async def update_user(db: AsyncSession, user_id: int, schema: UserUpdate, requester_id: int) -> User:
    if user_id == requester_id:
        raise AppError("self_modify", "Ne možete mijenjati vlastiti račun", 403)

    user = await user_repo.update(db, user_id, schema)
    if not user:
        raise AppError("not_found", "Korisnik nije pronađen", 404)
    return user


async def delete_user(db: AsyncSession, user_id: int, requester_id: int) -> None:
    if user_id == requester_id:
        raise AppError("self_delete", "Ne možete obrisati vlastiti račun", 403)

    deleted = await user_repo.delete(db, user_id)
    if not deleted:
        raise AppError("not_found", "Korisnik nije pronađen", 404)
