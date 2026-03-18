from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config import SEDES
from database import init_db
from routers import register, auth

# Rutas relativas a la carpeta del frontend
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent.parent / "frontend"
TEMPLATES_DIR = FRONTEND_DIR / "templates"
STATIC_DIR = FRONTEND_DIR

# Inicializar aplicación
app = FastAPI(
    title="Gimnasio Antiguo API",
    description="Sistema de gestión para gimnasio con temática espartana",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montar archivos estáticos
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Configurar templates
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Incluir routers
app.include_router(register.router)
app.include_router(auth.router)

# Inicializar base de datos al iniciar
@app.on_event("startup")
def startup_event():
    init_db()
    print("🏛️ Gimnasio Antiguo - Servidor iniciado")
    print("📊 Base de datos inicializada")

# Ruta principal
@app.get("/")
async def home(request: Request):
    """Página principal del gimnasio"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "sedes": SEDES
    })

# Health check
@app.get("/health")
async def health_check():
    """Verifica el estado del servidor"""
    return {"status": "healthy", "message": "Gimnasio Antiguo API está funcionando"}