from repositories.user_repository import UserRepository
from models.user import User
from schemas.user import UserCreate
from core.security import hash_password


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def create_user(self, data: UserCreate) -> User:
        if await self.repo.get_by_email(data.email):
            raise ValueError("Email already exists")

        user = User(
            email=data.email,
            password=hash_password(data.password),
        )
        return await self.repo.create(user)
