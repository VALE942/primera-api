from sqlalchemy import Column, Integer, Numeric, String

from app.database.database import Base

class Instalacion(Base):
    __tablename__ = "instalaciones"

    id = Column(Integer, primary_key=True, index=True)
    nombre_instalacion = Column(String(100), nullable=False)
    codigo_medidor = Column(String(50), nullable=False)
    direccion = Column(String(100), nullable=True)
    tipo_instalacion = Column(String(100), nullable=True, index=True)
    capacidad = Column(Numeric(10, 2), nullable=True)