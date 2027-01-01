from fastapi.testclient import TestClient
from Backend.main import app
import pytest
from Backend.database import Base, get_db
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from datetime import datetime, timezone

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

def test_filter_type(client):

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

    assert len(data) == 1
    assert data[0]["type"] == "income"
    assert data[0]["category"] == "Salary"
    assert data[0]["amount"] == "1000.00"

def test_filter_category(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "income",
            "category": "Food",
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

    response = client.get("/transactions?category=Food")

    assert response.status_code == 200

    assert income.status_code == 201
    assert expense.status_code == 201

    data = response.json()

    assert len(data) == 2
    assert data[0]["category"] == "Food"
    assert data[1]["category"] == "Food"
    assert data[0]["amount"] == "300.00"
    assert data[1]["amount"] == "200.00"

def test_filter_combine(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Food",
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

    expense2 = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "for test",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense3 = client.post(
        "/transactions",
        json= {
            "amount": 500.00,
            "type": "expense",
            "category": "Transportation",
            "description": "for test",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    response = client.get("/transactions?type=expense&category=Food")

    assert response.status_code == 200

    assert income.status_code == 201
    assert expense.status_code == 201
    assert expense2.status_code == 201
    assert expense3.status_code == 201

    data = response.json()

    assert len(data) == 2
    assert data[0]["type"] == "expense"
    assert data[1]["type"] == "expense"
    assert data[0]["category"] == "Food"
    assert data[1]["category"] == "Food"

    assert {item["amount"] for item in data} == {
        "200.00", 
        "300.00"
    }

def test_pagination(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    income2 = client.post(
        "/transactions",
        json= {
            "amount": 2000.00,
            "type": "income",
            "category": "Food",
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

    expense2 = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "for test",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense3 = client.post(
        "/transactions",
        json= {
            "amount": 500.00,
            "type": "expense",
            "category": "Transportation",
            "description": "for test",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    response = client.get("/transactions?skip=0&limit=2")

    response2 = client.get("/transactions?skip=2&limit=2")

    assert response2.status_code == 200
    assert response.status_code == 200
    assert income.status_code == 201
    assert income2.status_code == 201
    assert expense.status_code == 201
    assert expense2.status_code == 201
    assert expense3.status_code == 201

    data = response.json()

    assert len(data) == 2
    assert data[0]["category"] == "Food"
    assert data[1]["category"] == "Food"
    assert data[0]["amount"] == "1000.00"
    assert data[1]["amount"] == "2000.00"

    data2 = response2.json()

    assert len(data2) == 2
    assert data2[0]["category"] == "Food"
    assert data2[1]["category"] == "Food"
    assert data2[0]["amount"] == "200.00"
    assert data2[1]["amount"] == "300.00"

def test_pagination_out_of_range(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 200.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    response = client.get("/transactions?skip=10&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 0

def test_invalid(client):

    response = client.post(
        "/transactions",
        json= {
            "amount": -100.00,
            "type": "savings",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    assert response.status_code == 422

def test_invalid_category(client):

    response = client.post(
        "/transactions",
        json= {
            "amount": 100.00,
            "type": "savings",
            "category": "",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    assert response.status_code == 422

    data = response.json()

    assert "detail" in data

    print(data["detail"])

def test_missing_fields(client):

    response = client.post(
        "/transactions",
        json= {
            "amount": 100.00,
            "type": "income",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    assert response.status_code == 422

    data = response.json()

    assert "detail" in data

    print(data["detail"])

def test_update_not_found(client):

    response = client.put(
        "/transactions/9999",
        json= {
            "amount": 100.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Transaction not found"

def test_delete_not_found(client):

    response = client.delete("/transactions/9999")

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Transaction not Found"

def test_invalid_transactions_id(client):

    response = client.get("/transactions/abc")

    response2 = client.put("/transactions/abc", json={
    "amount": 100.00,
    "type": "income",
    "category": "Salary"
})
    response3 = client.delete("/transactions/abc")

    assert response.status_code == 422
    assert response2.status_code == 422
    assert response3.status_code == 422

def test_white_space(client):

    response = client.post(
        "/transactions",
        json= {
            "amount": 100.00,
            "type": "income",
            "category": "   ",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    assert response.status_code == 422

    data = response.json()

    assert "detail" in data

    print(data["detail"])

def test_pagination_final_page(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    income2 = client.post(
        "/transactions",
        json= {
            "amount": 2000.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense = client.post(
        "/transactions",
        json= {
            "amount": 500.00,
            "type": "expense",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense2 = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    expense3 = client.post(
        "/transactions",
        json= {
            "amount": 200.00,
            "type": "expense",
            "category": "Transportation",
            "description": "idk",
            "date": "2026-11-15T12:00:00+00:00"
        }
    )

    response = client.get("/transactions?skip=4&limit=2")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["description"] == "idk"
    assert data[0]["amount"] == "200.00"

def test_date_filter(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-14T12:00:00+00:00"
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

    expense2 = client.post(
        "/transactions",
        json= {
            "amount": 300.00,
            "type": "expense",
            "category": "Food",
            "description": "for test",
            "date": "2026-11-20T23:59:59+00:00"
        }
    )

    response = client.get(
    "/transactions",
    params={
        "start_date": "2026-11-15T00:00:00+00:00",
        "end_date": "2026-11-20T23:59:59+00:00"
    }
)
    
    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    assert datetime.fromisoformat(data[0]["date"]) >= datetime(
        2026,11,15,12,0,0,tzinfo=timezone.utc
    )

    assert datetime.fromisoformat(data[1]["date"]) <= datetime(
        2026,11,20,23,59,59,tzinfo=timezone.utc
    )

def test_summry_monthly_income(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1500.00,
            "type": "income",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-14T12:00:00+00:00"
        }
    )

    response = client.get("/summary/monthly?year=2026&month=11")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["month"] == 11
    assert data["income"] == 1500
    assert data["expense"] == 0
    assert data["balance"] == 1500

def test_summry_monthly_expense(client):

    expense = client.post(
        "/transactions",
        json= {
            "amount": 500.00,
            "type": "expense",
            "category": "Food",
            "description": "idk",
            "date": "2026-11-14T12:00:00+00:00"
        }
    )

    response = client.get("/summary/monthly?year=2026&month=11")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["month"] == 11
    assert data["income"] == 0
    assert data["expense"] == 500
    assert data["balance"] == -500

def test_first_day(client):

    income = client.post(
        "/transactions",
        json= {
            "amount": 1000.00,
            "type": "income",
            "category": "Salary",
            "description": "idk",
            "date": "2026-11-01T00:00:00+00:00"
        }
    )

    response = client.get("/summary/monthly?year=2026&month=11")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["month"] == 11
    assert data["income"] == 1000
    assert data["expense"] == 0
    assert data["balance"] == 1000

def test_last_day(client):

    expense = client.post(
        "/transactions",
        json= {
            "amount": 500.00,
            "type": "expense",
            "category": "Utilities",
            "description": "idk",
            "date": "2026-11-30T23:59:59+00:00"
        }
    )

    response = client.get("/summary/monthly?year=2026&month=11")

    assert response.status_code == 200

    data = response.json()

    assert data["year"] == 2026
    assert data["month"] == 11
    assert data["income"] == 0
    assert data["expense"] == 500
    assert data["balance"] == -500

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

