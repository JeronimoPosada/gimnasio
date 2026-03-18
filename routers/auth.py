from pathlib import Path

from fastapi import APIRouter, Form, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from starlette.responses import HTMLResponse, RedirectResponse
import hashlib
from database import get_user_by_email, get_user_by_id, get_user_subscription, get_attendance_count, register_attendance
from config import SEDES

router = APIRouter(prefix="/auth", tags=["Autenticación"])

# Rutas relativas al frontend
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR.parents[3] / "frontend" / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

def hash_password(password: str) -> str:
    """Hashea la contraseña con SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Verifica si la contraseña coincide con el hash"""
    return hash_password(password) == hashed

@router.get("/login")
async def login_page(request: Request):
    """Muestra la página de login"""
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login", response_class=HTMLResponse)
async def login_usuario(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    """Autentica un usuario"""
    
    user = get_user_by_email(email)
    
    if not user:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "title": "Error de Autenticación",
            "message": "Correo o contraseña incorrectos"
        })
    
    if not user['activo']:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "title": "Cuenta Inactiva",
            "message": "Tu cuenta está desactivada. Contacta al administrador."
        })
    
    if not verify_password(password, user['password_hash']):
        return templates.TemplateResponse("error.html", {
            "request": request,
            "title": "Error de Autenticación",
            "message": "Correo o contraseña incorrectos"
        })
    
    return RedirectResponse(url=f"/auth/dashboard/{user['id']}", status_code=303)

@router.get("/dashboard/{user_id}")
async def dashboard(user_id: int, request: Request):
    """Muestra el dashboard del usuario"""
    
    user = get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    subscription = get_user_subscription(user_id)
    attendance_count = get_attendance_count(user_id)
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "subscription": subscription,
        "attendance_count": attendance_count
    })

@router.get("/checkin/{user_id}")
async def checkin_page(user_id: int, request: Request):
    """Muestra la página de check-in"""
    return templates.TemplateResponse("checkin.html", {
        "request": request,
        "user_id": user_id,
        "sedes": SEDES
    })

@router.post("/checkin/{user_id}", response_class=HTMLResponse)
async def registrar_checkin(user_id: int, request: Request, sede: str = Form(...)):
    """Registra la entrada de un usuario"""
    
    if sede not in SEDES:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "title": "Error",
            "message": "Sede no válida"
        })
    
    register_attendance(user_id, sede)
    
    return templates.TemplateResponse("checkin_success.html", {
        "request": request,
        "user_id": user_id,
        "sede": sede
    })

@router.get("/logout")
async def logout():
    """Cierra la sesión del usuario"""
    return RedirectResponse(url="/", status_code=303)