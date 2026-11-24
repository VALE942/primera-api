from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# Esquema para crear o actualizar un producto
class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)
    description: Optional[str] = None


# Esquema para devolver un producto
class ProductResponse(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)