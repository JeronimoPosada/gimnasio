from pathlib import Path

from fastapi import APIRouter, Form, Request
from fastapi.templating import Jinja2Templates
from starlette.responses import HTMLResponse
import hashlib
from database import create_user, create_subscription
from config import SEDES

router = APIRouter(prefix="/registro", tags=["Registro"])

# Rutas relativas al frontend
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR.parents[3] / "frontend" / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

def hash_password(password: str) -> str:
    """Hashea la contraseña con SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/", response_class=HTMLResponse)
async def registrar_usuario(
    request: Request,
    nombre: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    ubicacion: str = Form(...)
):
    """Registra un nuevo usuario en el sistema"""
    
    # Validar sede
    if ubicacion not in SEDES:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "title": "Error de Validación",
            "message": f"Sede no válida. Sedes disponibles: {', '.join(SEDES)}"
        })
    
    # Hashear contraseña
    password_hash = hash_password(password)
    
    # Crear usuario
    user_id = create_user(nombre, email, password_hash, ubicacion)
    
    if user_id:
        # Crear suscripción por defecto
        create_subscription(user_id)
        
        return templates.TemplateResponse("success.html", {
            "request": request,
            "title": "¡Registro Exitoso!",
            "nombre": nombre,
            "ubicacion": ubicacion
        })
    else:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "title": "Error de Registro",
            "message": f"El correo electrónico {email} ya está registrado."
        })

@router.get("/formulario")
async def formulario_registro(request: Request):
    """Muestra el formulario de registro"""
    return templates.TemplateResponse("registro.html", {
        "request": request,
        "sedes": SEDES
    })