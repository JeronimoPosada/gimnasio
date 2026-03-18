import os
from pathlib import Path

# Ruta del proyecto
BASE_DIR = Path(__file__).parent

# Base de datos
DB_FILE = BASE_DIR / "database.sqlite"

# Seguridad
SECRET_KEY = "tu_clave_secreta_muy_segura_cambiala_en_produccion"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Sedes disponibles
SEDES = ["Castilla", "Bello", "Poblado", "Robledo"]