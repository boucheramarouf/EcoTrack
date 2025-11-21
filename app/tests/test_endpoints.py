def test_stats_air_averages():
    admin_email = f"admin_{uuid.uuid4().hex[:8]}@example.com"
    db = SessionLocal()
    admin = db.query(User).filter_by(email=admin_email).first()
    if not admin:
        admin = User(
            email=admin_email,
            hashed_password=get_password_hash("adminpass"),
            full_name="Admin User",
            is_active=True,
            role="admin"
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
    db.close()
    login = client.post("/auth/login", data={
        "username": admin_email,
        "password": "adminpass"
    })
    token = login.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/stats/air/averages", params={
        "from_date": "2025-01-01",
        "to_date": "2025-12-31",
        "zone": 1
    }, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "averages" in data and "category" in data
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


import uuid
from app.core.database import SessionLocal
from app.models.models import User
from app.core.password import get_password_hash

def test_register_and_login():
    unique_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    response = client.post("/auth/register", json={
        "email": unique_email,
        "password": "testpass",
        "full_name": "Test User",
        "role": "user"
    })
    assert response.status_code in [200, 201, 400]
    response = client.post("/auth/login", data={
        "username": unique_email,
        "password": "testpass"
    })
    assert response.status_code == 200
    token = response.json().get("access_token")
    assert token


def test_get_users_filtered():
    admin_email = f"admin_{uuid.uuid4().hex[:8]}@example.com"
    db = SessionLocal()
 
    admin = db.query(User).filter_by(email=admin_email).first()
    if not admin:
        admin = User(
            email=admin_email,
            hashed_password=get_password_hash("adminpass"),
            full_name="Admin User",
            is_active=True,
            role="admin"
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
    db.close()
    
    login = client.post("/auth/login", data={
        "username": admin_email,
        "password": "adminpass"
    })
    assert login.status_code == 200
    token = login.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/admin/users/", params={
        "search": "testuser",
        "page": 1,
        "page_size": 10
    }, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "users" in data
    assert isinstance(data["users"], list)
