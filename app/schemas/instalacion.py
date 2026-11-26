from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InstalacionCreate(BaseModel):
    nombre_instalacion: str = Field(min_length=1, max_length=100)
    codigo_medidor: str = Field(min_length=1, max_length=50)
    direccion: Optional[str] = Field(default=None, max_length=100)
    tipo_instalacion: Optional[str] = Field(default=None, max_length=100)
    capacidad: Optional[float] = Field(default=None, ge=0)


class InstalacionResponse(InstalacionCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)