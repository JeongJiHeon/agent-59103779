"""Tests for authentication endpoints"""

import pytest
from httpx import AsyncClient
from app.models import User


@pytest.mark.asyncio
async def test_register_user(test_client: AsyncClient):
    """Test user registration"""
    response = await test_client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "password123",
            "full_name": "New User",
        },
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["username"] == "newuser"
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_user(test_client: AsyncClient, test_user: User):
    """Test registration with duplicate email"""
    response = await test_client.post(
        "/auth/register",
        json={
            "email": test_user.email,
            "username": "different",
            "password": "password123",
        },
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login(test_client: AsyncClient, test_user: User):
    """Test user login"""
    response = await test_client.post(
        "/auth/login",
        data={
            "username": test_user.username,
            "password": "testpassword123",
        },
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(test_client: AsyncClient, test_user: User):
    """Test login with wrong password"""
    response = await test_client.post(
        "/auth/login",
        data={
            "username": test_user.username,
            "password": "wrongpassword",
        },
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(test_client: AsyncClient, test_user: User):
    """Test getting current user info"""
    # Login first
    login_response = await test_client.post(
        "/auth/login",
        data={
            "username": test_user.username,
            "password": "testpassword123",
        },
    )
    token = login_response.json()["access_token"]
    
    # Get user info
    response = await test_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email
    assert data["username"] == test_user.username
