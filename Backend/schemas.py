from pydantic import BaseModel, Field, ConfigDict
from typing import Literal,Optional
from datetime import datetime
from decimal import Decimal

class TransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0,max_digits=12,decimal_places=2)
    type: Literal["income","expense"]
    category: str = Field(min_length=1)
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

