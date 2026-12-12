from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from httpx import AsyncClient, ASGITransport
from sqlalchemy.pool import NullPool
from sqlalchemy import select

import pytest_asyncio

from services.auth_service.app.main import app
from services.auth_service.app.models.user import User
from services.auth_service.app.database.session import get_db
from services.auth_service.app.database.base import Base
from services.auth_service.app.database.config import settings
from services.auth_service.app.repositories.user_repository import UserRepository


TEST_DATABASE_URL = settings.test_database_url

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    poolclass=NullPool
)

TestingSessionLocal = async_sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False
)

async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest_asyncio.fixture()
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


transport = ASGITransport(app=app)
@pytest_asyncio.fixture
async def client(setup_db):
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest_asyncio.fixture()
async def db_session(setup_db):
    async with TestingSessionLocal() as session:
        yield session

@pytest_asyncio.fixture()
async def create_user_helper(setup_db, client):
    async def _create_user(email, username, password, auth_role):
        if auth_role == "register":
            build_json = {"email": email, "username": username, "password": password}
            response = await client.post(f"/auth/{auth_role}", json=build_json)
            return response
        elif auth_role == "login":
            build_json = {"email": email, "password": password}
            response = await client.post(f"/auth/{auth_role}", json=build_json)
            return response
    return _create_user

@pytest_asyncio.fixture()
async def authenticated_token(create_user_helper):
    await create_user_helper(
        email="user1@example.com",
        username="user1",
        password="12345678",
        auth_role="register"
    )
    login_response = await create_user_helper(
        email="user1@example.com",
        username="user1",
        password="12345678",
        auth_role="login"
    )
    return login_response.json()["access_token"]

@pytest_asyncio.fixture()
async def admin_token(db_session, create_user_helper):
    await create_user_helper(
        email="admin@example.com",
        username="admin",
        password="12345678",
        auth_role="register"
    )

    user = await UserRepository(db_session).get_by_email("admin@example.com")
    user.is_superuser = True
    await db_session.commit()

    login_response = await create_user_helper(
        email="admin@example.com",
        username="admin",
        password="12345678",
        auth_role="login"
    )

    return login_response.json()["access_token"]

@pytest_asyncio.fixture()
async def get_user_helper(setup_db, db_session):
    async def _get_user(email):
        query = select(User).where(User.email == email)
        result = await db_session.execute(query)
        return result.scalar_one_or_none()
    return _get_user