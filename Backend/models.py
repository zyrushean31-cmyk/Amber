#Im themamba
from sqlalchemy import Column, Integer, String, DateTime, Numeric, TypeDecorator
from Backend.database import Base
from datetime import datetime, timezone

class UTCDateTime(TypeDecorator):
    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None

        if value.tzinfo is None:
            raise ValueError("Datetime must be timezone-aware")

        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        if value is None:
            return None

        return value.replace(tzinfo=timezone.utc)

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
        UTCDateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )