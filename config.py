import os
from pathlib import Path

# Ruta del proyecto
BASE_DIR = Path(__file__).parent

# Base de datos (PostgreSQL)
# Define DATABASE_URL en el entorno para no almacenar credenciales en código.
# Ejemplo: export DATABASE_URL="postgresql://usuario:pass@localhost:5432/gimnasio"
DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/gimnasio"
)

# Seguridad
SECRET_KEY = "tu_clave_secreta_muy_segura_cambiala_en_produccion"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Sedes disponibles
SEDES = ["Castilla", "Bello", "Poblado", "Robledo"]