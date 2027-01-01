from sqlalchemy import func
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from Backend import models, schemas
from Backend.database import engine, Base, get_db
from datetime import datetime, timezone
from decimal import Decimal

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title = "Amber",
    description = "Personal Finance Intelligence Platform"
)

@app.get("/")
def home():
    return {
        "status": "online",
        "message": "FastAPi is running"
    }

@app.post(
        "/transactions",
        response_model=schemas.TransactionResponse,
        status_code=201
    )
def create_transactions(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(get_db)
):

    new = models.Transaction(
        **transaction.model_dump(exclude_unset=True, exclude_none = True))

    db.add(new)
    db.commit()
    db.refresh(new)

    return new

@app.get(
        "/transactions",
        response_model=list[schemas.TransactionResponse]
    )
def get_transactions(
    db: Session = Depends(get_db),
    type: str | None = None,
    category: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    skip: int = Query(default=0,ge=0),
    limit: int = Query(default=20,gt=1,le=100)
):
    query = db.query(models.Transaction)

    if type:
        query = query.filter(models.Transaction.type == type)

    if category:
        query = query.filter(models.Transaction.category == category)

    if start_date:
        query = query.filter(models.Transaction.date >= start_date)

    if end_date:
        query = query.filter(models.Transaction.date <= end_date)

    query = query.order_by(models.Transaction.id)

    query = query.offset(skip).limit(limit)

    return query.all()

@app.put(
        "/transactions/{transaction_id}",
        response_model=schemas.TransactionResponse
    )
def put_transactions(
    transaction_id: int,
    transaction: schemas.TransactionCreate,
    db: Session = Depends(get_db)
):

    new = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )

    if new is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    for key,value in transaction.model_dump(
        exclude_unset=True,
        exclude_none=True
    ).items():
        setattr(new, key, value)

    db.commit()
    db.refresh(new)

    return new

@app.delete("/transactions/{transaction_id}")
def delete_transactions(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    transaction = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )

    if transaction is None:
        raise HTTPException(
            status_code =404,
            detail="Transaction not Found"
        )

    elif transaction:
        db.delete(transaction)
        db.commit()
        return {"message": "Transaction Deleted Successfully"}

@app.get(
        "/transactions/{transaction_id}",
        response_model=schemas.TransactionResponse
    )
def id(
    transaction_id: int,
    db: Session = Depends(get_db)
):

    transaction = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )
    
    if transaction is None:
        raise HTTPException(
            status_code =404,
            detail="Transaction not Found"
        )

    return transaction

@app.get("/summary")   
def get_summary(db: Session = Depends(get_db)):
    total_income = db.query(func.sum(models.Transaction.amount)).filter(
        models.Transaction.type == "income"
    ).scalar() or Decimal("0.00")

    total_expenses = db.query(func.sum(models.Transaction.amount)).filter(
        models.Transaction.type == "expense"
    ).scalar() or Decimal("0.00")

    balance = total_income - total_expenses

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }

@app.get("/summary/monthly")
def get_summary_monthly(
    year: int = Query(ge=2000, le=2100),
    month: int = Query(ge=1, le=12),
    db: Session = Depends(get_db)
):

   start_date = datetime(year,month,1,tzinfo=timezone.utc)

   if month == 12:
       end_date = datetime(year + 1,1,1,tzinfo=timezone.utc)
   else:
       end_date = datetime(year,month + 1,1,tzinfo=timezone.utc)

   total_income = db.query(func.sum(models.Transaction.amount)).filter(
       models.Transaction.type == "income",
       models.Transaction.date >= start_date,
       models.Transaction.date < end_date 
   ).scalar() or Decimal("0.00")

   total_expenses = db.query(func.sum(models.Transaction.amount)).filter(
       models.Transaction.type == "expense",
       models.Transaction.date >= start_date,
       models.Transaction.date < end_date
   ).scalar() or Decimal("0.00")

   balance = total_income - total_expenses

   return {
       "year": year,
       "month": month,
       "income": total_income,
       "expense": total_expenses,
       "balance": balance
   }

    