from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user import User
from src.security.auth import hash_password, verify_password

import uuid


class UserRepository:
    @classmethod
    async def get_by_email(cls, session: AsyncSession, email: str) -> Optional[User]:
        query = select(User).where(User.email == email)
        res = await session.execute(query)
        return res.scalar_one_or_none()

    @classmethod
    async def create(cls, session: AsyncSession, email: str, password: str) -> Optional[User]:
        user = User(email=email, hashed_password=hash_password(password))
        session.add(user)
        try:
            await session.commit()
            await session.refresh(user)
            return user
        except Exception:
            return None

    @classmethod
    async def validate_credentials(cls, session: AsyncSession, email: str, password: str) -> Optional[User]:
        user = await cls.get_by_email(session, email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    @classmethod
    async def get_by_id(cls, session: AsyncSession, user_id: str) -> Optional[User]:
        try:
            uuid_val = uuid.UUID(user_id)
        except Exception:
            return None
        
        stmt = select(User).where(User.id == uuid_val)
        res = await session.execute(stmt)
        return res.scalar_one_or_none()


