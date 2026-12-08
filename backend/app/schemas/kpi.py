"""Business KPI Schemas
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class KPIDefinition(BaseModel):
    id: str
    name: str
    family: str = Field(description="sales, customers, products, operations, payments, reviews")
    business_meaning: str
    mathematical_formula: str
    current_value: Optional[Any] = None
    unit: str
    grain: str
    limitations: str


class KPIResponse(BaseModel):
    metric: str
    name: str
    family: str
    value: Any
    unit: str
    definition: KPIDefinition
    timestamp: str
