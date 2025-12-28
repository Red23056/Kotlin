import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from crud import create_user, authenticate_user, get_user_by_username
from schemas import UserCreate
from auth import create_access_token, verify_password, get_password_hash

def test_create_user(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        username="testuser",
        full_name="Test User",
        password="testpass123"
    )
    
    user = create_user(db_session, user_data)
    
    assert user.email == "test@example.com"
    assert user.username == "testuser"
    assert user.full_name == "Test User"
    assert user.hashed_password != "testpass123"
    assert user.is_active == True
    assert user.is_admin == False

def test_authenticate_user(db_session: Session):
    user_data = UserCreate(
        email="auth@example.com",
        username="authuser",
        full_name="Auth User",
        password="authpass123"
    )
    
    create_user(db_session, user_data)
    
    authenticated_user = authenticate_user(db_session, "authuser", "authpass123")
    assert authenticated_user is not False
    assert authenticated_user.username == "authuser"
    
    failed_auth = authenticate_user(db_session, "authuser", "wrongpass")
    assert failed_auth == False
    
    failed_auth = authenticate_user(db_session, "nonexistent", "password")
    assert failed_auth == False

def test_password_hashing():
    password = "mysecretpassword"
    hashed = get_password_hash(password)
    
    assert hashed != password
    
    assert verify_password(password, hashed) == True
    assert verify_password("wrongpassword", hashed) == False

def test_create_access_token():
    data = {"sub": "testuser"}
    token = create_access_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 0