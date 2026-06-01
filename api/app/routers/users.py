from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, requires_role
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services import user_service

router = APIRouter()

_admin = Depends(requires_role("admin"))


@router.get("/", response_model=list[UserResponse])
async def list_users(
    current_user: User = _admin,
    db: AsyncSession = Depends(get_db),
):
    return await user_service.list_users(db)


@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(
    body: UserCreate,
    current_user: User = _admin,
    db: AsyncSession = Depends(get_db),
):
    return await user_service.create_user(db, body)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    body: UserUpdate,
    current_user: User = _admin,
    db: AsyncSession = Depends(get_db),
):
    return await user_service.update_user(db, user_id, body, current_user.id)


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    current_user: User = _admin,
    db: AsyncSession = Depends(get_db),
):
    await user_service.delete_user(db, user_id, current_user.id)
