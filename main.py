import hashlib
import os
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.database import Base, engine, get_db
from app.models.instalacion import Instalacion
from app.models.usuario import Usuario
from app.schemas.instalacion import InstalacionCreate, InstalacionResponse
from app.schemas.usuario import UsuarioCreate, UsuarioResponse

# Crea las tablas si no existen (los modelos ya están importados arriba)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Instalaciones y Usuarios")


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    hash_ = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + ":" + hash_.hex()


# ---------- INSTALACIONES ----------

@app.post("/instalacion", response_model=InstalacionResponse, status_code=201, tags=["Instalaciones"])
def create_instalacion(data: InstalacionCreate, db: Session = Depends(get_db)):
    instalacion = Instalacion(**data.model_dump())
    db.add(instalacion)
    db.commit()
    db.refresh(instalacion)
    return instalacion


@app.get("/instalacion", response_model=List[InstalacionResponse], tags=["Instalaciones"])
def list_instalacion(tipo_instalacion: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Instalacion)
    if tipo_instalacion:
        query = query.filter(Instalacion.tipo_instalacion.ilike(tipo_instalacion))
    return query.all()


@app.get("/instalacion/{instalacion_id}", response_model=InstalacionResponse, tags=["Instalaciones"])
def get_instalacion(instalacion_id: int, db: Session = Depends(get_db)):
    instalacion = db.get(Instalacion, instalacion_id)
    if not instalacion:
        raise HTTPException(status_code=404, detail="Instalación no encontrada")
    return instalacion


@app.put("/instalacion/{instalacion_id}", response_model=InstalacionResponse, tags=["Instalaciones"])
def update_instalacion(instalacion_id: int, data: InstalacionCreate, db: Session = Depends(get_db)):
    instalacion = db.get(Instalacion, instalacion_id)
    if not instalacion:
        raise HTTPException(status_code=404, detail="Instalación no encontrada")
    for key, value in data.model_dump().items():
        setattr(instalacion, key, value)
    db.commit()
    db.refresh(instalacion)
    return instalacion


@app.delete("/instalacion/{instalacion_id}", status_code=204, tags=["Instalaciones"])
def delete_instalacion(instalacion_id: int, db: Session = Depends(get_db)):
    instalacion = db.get(Instalacion, instalacion_id)
    if not instalacion:
        raise HTTPException(status_code=404, detail="Instalación no encontrada")
    db.delete(instalacion)
    db.commit()


# ---------- USUARIOS ----------

@app.post("/usuarios", response_model=UsuarioResponse, status_code=201, tags=["Usuarios"])
def create_usuario(data: UsuarioCreate, db: Session = Depends(get_db)):
    if db.query(Usuario).filter(Usuario.correo == data.correo).first():
        raise HTTPException(status_code=409, detail="El correo ya está registrado")

    usuario = Usuario(
        nombre=data.nombre,
        correo=data.correo,
        contrasena_hash=hash_password(data.contrasena),
    )
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="El correo ya está registrado")
    db.refresh(usuario)
    return usuario


@app.get("/usuarios", response_model=List[UsuarioResponse], tags=["Usuarios"])
def list_usuarios(db: Session = Depends(get_db)):
    return db.query(Usuario).all()


@app.get("/usuarios/{usuario_id}", response_model=UsuarioResponse, tags=["Usuarios"])
def get_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario


@app.put("/usuarios/{usuario_id}", response_model=UsuarioResponse, tags=["Usuarios"])
def update_usuario(usuario_id: int, data: UsuarioCreate, db: Session = Depends(get_db)):
    usuario = db.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    existente = db.query(Usuario).filter(
        Usuario.correo == data.correo, Usuario.id != usuario_id
    ).first()
    if existente:
        raise HTTPException(status_code=409, detail="El correo ya está registrado")

    usuario.nombre = data.nombre
    usuario.correo = data.correo
    usuario.contrasena_hash = hash_password(data.contrasena)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="El correo ya está registrado")
    db.refresh(usuario)
    return usuario


@app.delete("/usuarios/{usuario_id}", status_code=204, tags=["Usuarios"])
def delete_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    db.delete(usuario)
    db.commit()