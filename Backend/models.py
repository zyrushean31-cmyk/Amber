#Im themamba
from sqlalchemy import Column, Integer, String, DateTime, Numeric
from Backend.database import Base
from datetime import datetime, timezone

class Transaction(Base):
    __tablename__ = "transactions"
    id =Column(Integer,primary_key=True,index=True)
    #Transaction amount
    amount = Column(Numeric(12,2),nullable=False)
    #Type is about income
    type = Column(String,nullable=False)
    #Category is all about food,salary,and transport 
    category = Column(String,nullable=False)
    #More about transactional details,this is only optional that's why its True
    description = Column(String,nullable=True)
    #Date
    date = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )