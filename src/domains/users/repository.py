from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.users.model import User, UserRole

class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, email: str, hashed_password: str, role: UserRole = UserRole.STUDENT) -> User:
        user = User(email=email, hashed_password=hashed_password, role=role)
        self.session.add(user)
        return user