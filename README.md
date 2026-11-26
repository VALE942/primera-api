[README.md](https://github.com/user-attachments/files/35462773/README.md)
# API de Instalaciones y Usuarios

API REST desarrollada con **FastAPI** y **SQLAlchemy** que permite gestionar **instalaciones** y **usuarios** mediante operaciones CRUD (crear, consultar, actualizar y eliminar).

## Características

- CRUD completo de instalaciones, con filtro por tipo de instalación.
- CRUD completo de usuarios.
- Validación de campos obligatorios con Pydantic (respuesta `422` si faltan o son inválidos).
- Control de correos duplicados (respuesta `409`).
- Contraseñas almacenadas como hash (`scrypt`), nunca en texto plano. La API tampoco las devuelve.
- Códigos HTTP adecuados: `201`, `204`, `404`, `409` y `422`.
- Documentación interactiva generada automáticamente con Swagger en `/docs`.

## Tecnologías

| Tecnología | Uso |
|---|---|
| FastAPI | Framework web y definición de endpoints |
| Uvicorn | Servidor que ejecuta la aplicación |
| SQLAlchemy | ORM para comunicarse con la base de datos |
| Pydantic | Validación y serialización de datos |
| hashlib (scrypt) | Cifrado de contraseñas (librería estándar de Python) |

## Estructura del proyecto

```
tarea1_api/
├── main.py                      # Punto de entrada: endpoints y reglas de negocio
├── requirements.txt             # Dependencias del proyecto
├── .env                         # Variables de entorno (no se sube a Git)
├── .gitignore
└── app/
    ├── database/
    │   └── database.py          # Conexión a la base de datos y sesiones
    ├── models/
    │   ├── instalacion.py       # Tabla "instalaciones"
    │   └── usuario.py           # Tabla "usuarios"
    └── schemas/
        ├── instalacion.py       # Validación de datos de instalaciones
        └── usuario.py           # Validación de datos de usuarios
```

## Arquitectura en capas

El proyecto separa las responsabilidades en capas. Cada capa solo se comunica con la que tiene justo debajo.

```
        Cliente (Swagger / navegador / Postman)
                        │
                        ▼
┌─────────────────────────────────────────────┐
│  CAPA DE PRESENTACIÓN / API                 │
│  main.py                                    │
│  Recibe peticiones HTTP, aplica reglas de   │
│  negocio y devuelve respuestas y códigos    │
└─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────┐
│  CAPA DE VALIDACIÓN (Schemas)               │
│  app/schemas/                               │
│  Define y valida los datos que entran y     │
│  salen de la API                            │
└─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────┐
│  CAPA DE DATOS (Modelos)                    │
│  app/models/                                │
│  Representa las tablas de la base de datos  │
│  como clases de Python                      │
└─────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────┐
│  CAPA DE PERSISTENCIA (Base de datos)       │
│  app/database/database.py                   │
│  Conexión, sesiones y motor de SQLAlchemy   │
└─────────────────────────────────────────────┘
                        │
                        ▼
                  Base de datos
```

| Capa | Ubicación | Responsabilidad | Qué NO hace |
|---|---|---|---|
| Presentación / API | `main.py` | Define las rutas, recibe las peticiones, aplica reglas de negocio (correo duplicado, hash de contraseña, errores 404 y 409) y devuelve la respuesta | No define la estructura de las tablas |
| Validación | `app/schemas/` | Describe qué campos entran y salen, sus tipos y restricciones | No accede a la base de datos |
| Datos | `app/models/` | Define las tablas y columnas | No valida datos de entrada ni conoce HTTP |
| Persistencia | `app/database/` | Crea el motor, las sesiones y la clase base de los modelos | No contiene lógica de negocio |

## Qué hace cada archivo

### `main.py`

Es el archivo principal. Contiene:

- La creación de la aplicación (`app = FastAPI(...)`).
- La llamada a `Base.metadata.create_all(...)`, que crea las tablas si todavía no existen.
- La función `hash_password`, que genera un salt aleatorio y cifra la contraseña con `scrypt`. Se guarda como `salt:hash` en hexadecimal.
- Los endpoints de **instalaciones** y de **usuarios** (ver tabla de endpoints más abajo).

Cada endpoint recibe la sesión de base de datos mediante `Depends(get_db)`, y FastAPI se encarga de abrirla y cerrarla en cada petición.

### `app/database/database.py`

Configura la conexión con la base de datos. Expone tres elementos que usa el resto del proyecto:

- `engine`: el motor de conexión de SQLAlchemy.
- `Base`: la clase de la que heredan todos los modelos.
- `get_db`: una función que entrega una sesión de base de datos por cada petición y la cierra al terminar.

### `app/models/instalacion.py`

Define la clase `Instalacion`, asociada a la tabla `instalaciones`.

| Columna | Tipo | Obligatoria |
|---|---|---|
| `id` | Entero (clave primaria) | Sí |
| `nombre_instalacion` | Texto (100) | Sí |
| `codigo_medidor` | Texto (50) | Sí |
| `direccion` | Texto (100) | No |
| `tipo_instalacion` | Texto (100) | No |
| `capacidad` | Numérico (10, 2) | No |

### `app/models/usuario.py`

Define la clase `Usuario`, asociada a la tabla `usuarios`.

| Columna | Tipo | Obligatoria |
|---|---|---|
| `id` | Entero (clave primaria) | Sí |
| `nombre` | Texto (100) | Sí |
| `correo` | Texto (100), **único** | Sí |
| `contrasena_hash` | Texto (255) | Sí |

La restricción `unique=True` en `correo` es la garantía final contra duplicados, incluso si dos peticiones llegan al mismo tiempo.

### `app/schemas/instalacion.py`

- `InstalacionCreate`: datos que el cliente envía al crear o actualizar. `nombre_instalacion` y `codigo_medidor` son obligatorios y no pueden estar vacíos. `capacidad` no puede ser negativa.
- `InstalacionResponse`: lo que la API devuelve. Es igual que el anterior más el campo `id`.

### `app/schemas/usuario.py`

- `UsuarioCreate`: datos que el cliente envía. Exige `nombre`, `correo` con formato válido y `contrasena` de mínimo 8 caracteres.
- `UsuarioResponse`: lo que la API devuelve (`id`, `nombre`, `correo`). **No incluye la contraseña**, ni siquiera el hash.

Los modelos (SQLAlchemy) y los schemas (Pydantic) son clases distintas a propósito: el modelo representa la tabla, y el schema representa lo que se acepta y se muestra.

## Endpoints

### Instalaciones

| Método | Ruta | Descripción | Códigos |
|---|---|---|---|
| POST | `/instalacion` | Registrar una instalación | 201, 422 |
| GET | `/instalacion` | Listar todas (acepta `?tipo_instalacion=`) | 200 |
| GET | `/instalacion/{id}` | Consultar una por ID | 200, 404 |
| PUT | `/instalacion/{id}` | Actualizar una instalación | 200, 404, 422 |
| DELETE | `/instalacion/{id}` | Eliminar una instalación | 204, 404 |

Ejemplo de filtro: `GET /instalacion?tipo_instalacion=industrial` (no distingue mayúsculas de minúsculas).

### Usuarios

| Método | Ruta | Descripción | Códigos |
|---|---|---|---|
| POST | `/usuarios` | Registrar un usuario | 201, 409, 422 |
| GET | `/usuarios` | Listar todos | 200 |
| GET | `/usuarios/{id}` | Consultar uno por ID | 200, 404 |
| PUT | `/usuarios/{id}` | Actualizar un usuario | 200, 404, 409, 422 |
| DELETE | `/usuarios/{id}` | Eliminar un usuario | 204, 404 |

## Flujo de una petición

Ejemplo: `POST /usuarios` con `{"nombre": "Ana", "correo": "ana@mail.com", "contrasena": "clave12345"}`.

1. **Presentación (`main.py`)**: FastAPI recibe la petición y la dirige a `create_usuario`.
2. **Validación (`schemas/usuario.py`)**: `UsuarioCreate` comprueba los campos. Si algo falla, responde `422` y el flujo termina aquí.
3. **Reglas de negocio (`main.py`)**: se consulta si el correo ya existe. Si existe, responde `409`.
4. **Seguridad (`main.py`)**: `hash_password` convierte la contraseña en un hash.
5. **Datos (`models/usuario.py`)**: se crea un objeto `Usuario` con el hash en lugar de la contraseña.
6. **Persistencia (`database.py`)**: la sesión guarda el registro en la base de datos con `commit`.
7. **Respuesta**: `UsuarioResponse` devuelve `id`, `nombre` y `correo` con código `201`. La contraseña nunca sale.

## Instalación y ejecución

1. Crear y activar el entorno virtual (en PowerShell):

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

2. Instalar las dependencias:

```powershell
pip install -r requirements.txt
```

3. Iniciar el servidor:

```powershell
uvicorn main:app --reload
```

4. Abrir la documentación interactiva en el navegador:

```
http://127.0.0.1:8000/docs
```

Desde ahí se puede probar cada endpoint con el botón **Try it out**.

## Ejemplos de datos para probar

Crear un usuario (`POST /usuarios`):

```json
{
  "nombre": "Ana",
  "correo": "ana@mail.com",
  "contrasena": "clave12345"
}
```

Crear una instalación (`POST /instalacion`):

```json
{
  "nombre_instalacion": "Planta Norte",
  "codigo_medidor": "MED-001",
  "direccion": "Calle 10",
  "tipo_instalacion": "industrial",
  "capacidad": 150.5
}
```

## Notas

- Si cambias la estructura de una tabla después de haberla creado, `create_all` no la modifica. Hay que borrar la base de datos (o usar una herramienta de migraciones como Alembic).
- El archivo `.env` contiene configuración sensible y no debe subirse al repositorio.
- Esta API todavía no incluye inicio de sesión ni autenticación. Los usuarios se guardan con la contraseña cifrada, pero no hay un endpoint de login.
