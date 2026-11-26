from pydantic import BaseModel, ConfigDict, Field
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

class UsuarioCreate(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    correo: str = Field(pattern=EMAIL_PATTERN, max_length=100)
    contrasena: str = Field(min_length=8, max_length=100)


class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    correo: str

    model_config = ConfigDict(from_attributes=True)