from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from repositories.user_repository import UserRepository
from services.user_service import UserService
from schemas.user import UserCreate, UserOut

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserOut)
async def create_user(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    service = UserService(UserRepository(db))
    try:
        return await service.create_user(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
