from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import get_async_session
from src.schemas.user import UserCreate, UserLogin, UserOut
from src.repository.user_repo import UserRepository
from src.security.auth import create_access_token, decode_token, blacklist_token, is_token_blacklisted

router = APIRouter(prefix="", tags=["Пользователи"])
bearer = HTTPBearer(auto_error=False)


@router.post(
    "/register", response_model=UserOut,
    status_code=status.HTTP_201_CREATED, summary='Регистрация пользователя'
)
async def register_user(schema: UserCreate, session: AsyncSession = Depends(get_async_session)):
    check_existing = await UserRepository.get_by_email(session, schema.email)
    if check_existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = await UserRepository.create(session, schema.email, schema.password)
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid could not commit")
    return user


@router.post("/login", summary='Логин в аккаунт пользователя')
async def login(schema: UserLogin, session: AsyncSession = Depends(get_async_session)):
    user = await UserRepository.validate_credentials(session, schema.email, schema.password)

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(subject=str(user.id))
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=UserOut, summary='Получение инфо о пользователе')
async def me(
        creds: HTTPAuthorizationCredentials | None = Depends(bearer), session: AsyncSession = Depends(get_async_session)
):
    if creds is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")

    try:
        data = decode_token(creds.credentials)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    jti = data.get("jti")
    if jti and is_token_blacklisted(jti):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token revoked")
    user_id = data.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    
    user = await UserRepository.get_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post("/logout", summary='Выход из аккаунта пользователя')
async def logout(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if creds is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")

    try:
        data = decode_token(creds.credentials)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    jti = data.get("jti")
    exp = data.get("exp")
    if jti and exp:
        blacklist_token(jti, int(exp))

    return {"detail": "Logged out"}


