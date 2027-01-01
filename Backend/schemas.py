from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Literal,Optional
from datetime import datetime
from decimal import Decimal

class TransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0,max_digits=12,decimal_places=2)
    type: Literal["income","expense"]
    category: str = Field(min_length=1)
    @field_validator("category")
    @classmethod
    def category_must_not_be_empty(cls, value):
        value = value.strip()

        if not value or not value.strip():
            raise ValueError("Category cannot be empty")
        return value
    
    description: Optional[str] = None
    date: Optional[datetime] = None

class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    amount: Decimal
    type: str
    category: str
    description: Optional[str] = None
    date: datetime

