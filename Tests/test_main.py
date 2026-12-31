from fastapi.testclient import TestClient
from Backend.main import app
import pytest
from Backend.database import Base, get_db
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "status": "online",
        "message": "FastAPi is running"
    }

def test_create_transactions(client):
    response = client.post(
        "/transactions",
        json={
            "description": "Lunch",
            "amount": 150.00,
            "type": "expense",
            "category": "Food"
        }
    )
    print(response.json())
    assert response.status_code == 201
    assert response.json()["description"] == "Lunch"

def test_get_transactions(client):
    response = client.get("/transactions")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_transactions(client):
    created = client.post(
        "/transactions",
        json={
            "amount": 150.00,
            "type": "expense",
            "category": "Food",
            "description": "Lunch"
        }
    )

    transaction_id = created.json()["id"]

    response = client.get(f"/transactions/{transaction_id}")

    assert response.status_code == 200
    assert response.json()["id"] == transaction_id

def test_transactions_not_found(client):
    response = client.get("/transactions/9999")

    assert response.status_code == 404

def test_delete_transactions(client):
    created = client.post(
        "/transactions",
        json={
            "amount": 150.00,
            "type": "expense",
            "category": "Food",
            "description": "Lunch"
        }
    )

    transaction_id = created.json()["id"]

    response = client.delete(f"/transactions/{transaction_id}")
    get = client.get(f"/transactions/{transaction_id}")

    assert response.status_code == 200
    assert get.status_code == 404

def test_update_transactions(client):
    created = client.post(
        "/transactions",
        json={
            "amount": 150.00,
            "type": "expense",
            "category": "Food",
            "description": "Updated Lunch"
        }
    )

    transaction_id = created.json()["id"]

    response = client.put(
        f"/transactions/{transaction_id}",
        json= {
            "description": "Updated Lunch",
            "amount": 200.00,
            "type": "expense",
            "category": "Food"
        }
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Updated Lunch"

def test_summary(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Food",
            "description": "Updated"
        }
    )

    expenses = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "Updated"
        }
    )

    response = client.get("/summary")

    assert income.status_code == 201
    assert expenses.status_code == 201
    assert response.status_code == 200

    data = response.json()

    assert data["total_income"] == 1000
    assert data["total_expenses"] == 300
    assert data["balance"] == 700

def test_summary_date(client):
    # DECEMBER INCOME
    income = client.post(
        "/transactions",
        json= {
            "date": "2026-12-15T12:00:00+00:00",
            "amount": 1000.00,
            "type": "income",
            "category": "Food",
            "description": "Im themamba"
        }
    )

    expense = client.post(
        "/transactions",
        json= {
            "date": "2026-12-15T12:00:00+00:00",
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "Im themamba"
        }
    )

    #NOVEMBER INCOME
    november = client.post(
        "/transactions",
        json={
            "amount": 500.00,
            "type": "income",
            "category": "Salary",
            "description": "November income",
            "date": "2026-11-15T12:00:00+00:00"
    })


    response = client.get(
        "/summary/monthly",
        params = {
            "year": 2026,
            "month": 12
        }
    )

    assert income.status_code == 201
    assert expense.status_code == 201
    assert november.status_code == 201 

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["month"] == 12
    assert data["income"] == 1000
    assert data["expense"] == 300
    assert data["balance"] == 700

def test_empty_month(client):

    response = client.get(
        "/summary/monthly",
        params={
            "year": 2026,
            "month": 10
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["month"] == 10
    assert data["income"] == 0
    assert data["expense"] == 0
    assert data["balance"] == 0

def test_filter(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Salary",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense = client.post(
        "/transactions",
        json= {
            "amount": 200.00,
            "type": "expense",
            "category": "Food",
            "description": "for test",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    response = client.get("/transactions?type=income")

    assert response.status_code == 200

    assert income.status_code == 201
    assert expense.status_code == 201

    data = response.json()

    assert data["type"] == "income"
    assert data["category"] == "Salary"
    assert data["amount"] == 1000


@pytest.fixture
def client():
    SQLALCHEMY_DATABASE_URL = "sqlite://"

    test_engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()