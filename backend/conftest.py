"""
Pytest Configuration
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from main import app
from app.models import Role, User
from app.security import PasswordUtils


# Test database
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    """Create test client"""
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db():
    """Create test database session"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def setup_roles(db):
    """Create default roles for testing"""
    roles = [
        Role(name="admin", description="Administrator", is_active=True),
        Role(name="user", description="Regular user", is_active=True),
        Role(name="moderator", description="Moderator", is_active=True),
    ]
    for role in roles:
        db.add(role)
    db.commit()
    return {role.name: role for role in roles}


@pytest.fixture
def admin_user(db, setup_roles):
    """Create admin user for testing"""
    user = User(
        username="admin",
        email="admin@test.com",
        full_name="Admin User",
        hashed_password=PasswordUtils.hash_password("admin123"),
        is_active=True,
        is_verified=True,
    )
    user.roles.append(setup_roles["admin"])
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def regular_user(db, setup_roles):
    """Create regular user for testing"""
    user = User(
        username="user",
        email="user@test.com",
        full_name="Regular User",
        hashed_password=PasswordUtils.hash_password("user123"),
        is_active=True,
        is_verified=True,
    )
    user.roles.append(setup_roles["user"])
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
