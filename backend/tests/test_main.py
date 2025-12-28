import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import json

def test_register_user(test_client: TestClient):
    response = test_client.post("/register", json={
        "email": "newuser@example.com",
        "username": "newuser",
        "full_name": "New User",
        "password": "newpass123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["username"] == "newuser"
    assert "hashed_password" not in data

def test_register_duplicate_email(test_client: TestClient):
    test_client.post("/register", json={
        "email": "duplicate@example.com",
        "username": "user1",
        "full_name": "User One",
        "password": "pass123"
    })
    
    response = test_client.post("/register", json={
        "email": "duplicate@example.com",
        "username": "user2",
        "full_name": "User Two",
        "password": "pass456"
    })
    
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]

def test_login_success(test_client: TestClient):
    test_client.post("/register", json={
        "email": "login@example.com",
        "username": "loginuser",
        "full_name": "Login User",
        "password": "loginpass123"
    })
    
    response = test_client.post("/token", 
        data={
            "username": "loginuser",
            "password": "loginpass123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password(test_client: TestClient):
    test_client.post("/register", json={
        "email": "wrongpass@example.com",
        "username": "wrongpass",
        "full_name": "Test",
        "password": "correctpass"
    })
    
    response = test_client.post("/token",
        data={
            "username": "wrongpass",
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401

def test_protected_endpoint_no_token(test_client: TestClient):
    response = test_client.get("/users/me")
    assert response.status_code == 401

def test_protected_endpoint_with_token(test_client: TestClient):
    test_client.post("/register", json={
        "email": "protected@example.com",
        "username": "protecteduser",
        "full_name": "Protected User",
        "password": "protected123"
    })
    
    login_response = test_client.post("/token",
        data={
            "username": "protecteduser",
            "password": "protected123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    response = test_client.get("/users/me", 
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "protecteduser"

def test_create_event_unauthorized(test_client: TestClient):
    response = test_client.post("/events", json={
        "title": "Unauthorized Event",
        "description": "Test",
        "date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
        "location": "Test",
        "total_tickets": 100,
        "price": 50.0
    })
    
    assert response.status_code == 401

def test_get_events(test_client: TestClient):
    response = test_client.get("/events")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_and_get_ticket(test_client: TestClient):
    test_client.post("/register", json={
        "email": "tickettest@example.com",
        "username": "tickettest",
        "full_name": "Ticket Test",
        "password": "ticket123"
    })
    
    login_response = test_client.post("/token",
        data={
            "username": "tickettest",
            "password": "ticket123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    response = test_client.get("/tickets/my",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert response.json() == []

def test_homepage(test_client: TestClient):
    response = test_client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]