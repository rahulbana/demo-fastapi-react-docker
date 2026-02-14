"""
Authentication Tests
"""

import pytest
from app.security import TokenUtils, PasswordUtils


class TestPasswordHashing:
    """Test password hashing and verification"""

    def test_hash_password(self):
        """Test password hashing"""
        password = "mysecurepassword"
        hashed = PasswordUtils.hash_password(password)
        
        assert hashed != password
        assert PasswordUtils.verify_password(password, hashed)

    def test_verify_password_fails_with_wrong_password(self):
        """Test password verification fails with wrong password"""
        password = "mysecurepassword"
        hashed = PasswordUtils.hash_password(password)
        
        assert not PasswordUtils.verify_password("wrongpassword", hashed)


class TestJWTTokens:
    """Test JWT token creation and verification"""

    def test_create_access_token(self):
        """Test creating access token"""
        data = {"sub": "1"}
        token = TokenUtils.create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)

    def test_verify_access_token(self):
        """Test verifying access token"""
        data = {"sub": "1"}
        token = TokenUtils.create_access_token(data)
        
        payload = TokenUtils.verify_token(token, token_type="access")
        
        assert payload is not None
        assert payload["sub"] == "1"
        assert payload["type"] == "access"

    def test_verify_token_invalid_type(self):
        """Test verifying token with wrong type"""
        data = {"sub": "1"}
        token = TokenUtils.create_access_token(data)
        
        # Try to verify as refresh token
        payload = TokenUtils.verify_token(token, token_type="refresh")
        
        assert payload is None

    def test_create_refresh_token(self):
        """Test creating refresh token"""
        data = {"sub": "1"}
        token = TokenUtils.create_refresh_token(data)
        
        payload = TokenUtils.verify_token(token, token_type="refresh")
        
        assert payload is not None
        assert payload["sub"] == "1"
        assert payload["type"] == "refresh"


class TestAuthenticationAPI:
    """Test authentication API endpoints"""

    def test_register_new_user(self, client):
        """Test user registration"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "full_name": "Test User",
                "password": "securepassword123",
            },
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"

    def test_register_duplicate_username(self, client, regular_user):
        """Test registering with duplicate username fails"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": regular_user.username,
                "email": "newemail@example.com",
                "full_name": "Another User",
                "password": "securepassword123",
            },
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    def test_login_success(self, client, admin_user):
        """Test successful login"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "admin123",
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == "admin"

    def test_login_invalid_password(self, client, admin_user):
        """Test login with invalid password"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "wrongpassword",
            },
        )
        
        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "nonexistent",
                "password": "password123",
            },
        )
        
        assert response.status_code == 401

    def test_refresh_token(self, client, admin_user):
        """Test refreshing access token"""
        # First login to get refresh token
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "admin123",
            },
        )
        refresh_token = login_response.json()["refresh_token"]
        
        # Refresh token
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_get_current_user_info(self, client, admin_user):
        """Test getting current user info"""
        # Login first
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "admin123",
            },
        )
        token = login_response.json()["access_token"]
        
        # Get user info
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "admin"
        assert data["email"] == "admin@test.com"
