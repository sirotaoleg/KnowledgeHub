from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.users.repository import UserRepository
from src.domains.users.model import User, UserRole
from src.core.security import get_password_hash, verify_password


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = UserRepository(session)

    async def register_user(self, email: str, password: str, role: UserRole = UserRole.STUDENT) -> User | None:
        existing_user = await self.repository.get_by_email(email)
        if existing_user:
            return None

        hashed_pw = get_password_hash(password)
        user = await self.repository.create(email=email, hashed_password=hashed_pw, role=role)
        await self.session.commit()
        return user

    async def authenticate(self, email: str, password: str) -> User | None:
        user = await self.repository.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user