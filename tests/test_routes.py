from fastapi.testclient import TestClient
from backend.app import app
import pytest
import uuid

client = TestClient(app)

def test_api_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_unauthorized_endpoints():
    # Attempting to fetch current profile without token should return 401
    response = client.get("/api/profile/me")
    assert response.status_code == 401

def test_signup_and_login():
    # Create unique random email to avoid collision on repeated test runs
    test_email = f"test_{uuid.uuid4().hex[:6]}@domain.com"
    test_password = "password123"
    
    # 1. Sign up
    signup_res = client.post(
        "/api/auth/signup", 
        json={"email": test_email, "password": test_password}
    )
    assert signup_res.status_code == 200
    assert signup_res.json()["email"] == test_email
    
    # 2. Login
    login_res = client.post(
        "/api/auth/login", 
        data={"username": test_email, "password": test_password}
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    
    # 3. Access Protected Route
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_res = client.get("/api/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == test_email
