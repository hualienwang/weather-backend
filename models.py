from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class WeatherQuery(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    city: str
    temperature: float
    description: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)