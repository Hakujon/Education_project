from pydantic import BaseModel, ConfigDict
from datetime import datetime


class Currency(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str


class Rate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    currency_1: str
    currency_2: str
    rate: float
    created_at: datetime
    updated_at: datetime
