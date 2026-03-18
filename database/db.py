import psycopg
from psycopg.errors import InvalidCatalogName
from psycopg.rows import dict_row
from urllib.parse import urlparse, urlunparse

from config import DB_URL
from datetime import datetime

def _ensure_database_exists(dsn: str):
    """Si la base de datos no existe, intenta crearla usando la db 'postgres'."""
    parsed = urlparse(dsn)
    dbname = parsed.path.lstrip("/")
    if not dbname:
        return

    # Conectar a la base de datos administrativa (postgres)
    admin_url = urlunparse(parsed._replace(path="/postgres"))
    try:
        with psycopg.connect(admin_url) as conn:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s",
                    (dbname,),
                )
                if cur.fetchone() is None:
                    cur.execute(f'CREATE DATABASE "{dbname}"')
    except Exception:
        # Si no puede conectarse al servidor o no tiene permisos, dejar que el error principal se propague.
        return


def get_db_connection():
    """Crea y retorna una conexión a la base de datos PostgreSQL."""
    try:
        return psycopg.connect(DB_URL, row_factory=dict_row)
    except (InvalidCatalogName, psycopg.OperationalError) as exc:
        # Si la base de datos no existe (PostgreSQL), intentamos crearla.
        message = str(exc).lower()
        if "no existe" in message or "does not exist" in message:
            _ensure_database_exists(DB_URL)
            return psycopg.connect(DB_URL, row_factory=dict_row)
        raise

def init_db():
    """Inicializa todas las tablas de la base de datos."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Tabla de usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            nombre TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            fecha_registro TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            activo BOOLEAN DEFAULT TRUE,
            ubicacion TEXT
        )
    """)

    # Tabla de membresías
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS membresias (
            id SERIAL PRIMARY KEY,
            nombre TEXT NOT NULL UNIQUE,
            descripcion TEXT,
            precio NUMERIC NOT NULL,
            duracion_dias INTEGER DEFAULT 30,
            activo BOOLEAN DEFAULT TRUE
        )
    """)

    # Tabla de suscripciones
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suscripciones (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            membresia_id INTEGER NOT NULL REFERENCES membresias(id),
            fecha_inicio DATE NOT NULL,
            fecha_fin DATE NOT NULL,
            estado TEXT DEFAULT 'activa'
        )
    """)

    # Tabla de asistencia
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS asistencia (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            fecha_entrada TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            fecha_salida TIMESTAMP WITH TIME ZONE,
            sede TEXT
        )
    """)

    # Tabla de sedes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sedes (
            id SERIAL PRIMARY KEY,
            nombre TEXT NOT NULL UNIQUE,
            direccion TEXT,
            telefono TEXT,
            activo BOOLEAN DEFAULT TRUE
        )
    """)

    # Insertar datos por defecto
    _insert_default_data(cursor)

    conn.commit()
    conn.close()

def _insert_default_data(cursor):
    """Inserta datos iniciales si no existen."""
    # Planes
    planes = [
        ('Espartano Básico', 'Acceso a sala de pesas', 29.99, 30),
        ('Guerrero Premium', 'Acceso completo + clases grupales', 49.99, 30),
        ('Legionario VIP', 'Todo incluido + entrenador personal', 79.99, 30)
    ]

    for plan in planes:
        cursor.execute(
            """
            INSERT INTO membresias (nombre, descripcion, precio, duracion_dias)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (nombre) DO NOTHING
            """,
            plan,
        )

    # Sedes
    from config import SEDES
    for sede in SEDES:
        cursor.execute(
            """
            INSERT INTO sedes (nombre) VALUES (%s)
            ON CONFLICT (nombre) DO NOTHING
            """,
            (sede,),
        )

# Funciones CRUD para usuarios
def create_user(nombre: str, email: str, password_hash: str, ubicacion: str = None):
    """Crea un nuevo usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users (nombre, email, password_hash, ubicacion)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (nombre, email, password_hash, ubicacion),
        )

        user_id = cursor.fetchone()["id"]
        conn.commit()
        return user_id
    except psycopg.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_email(email: str):
    """Obtiene un usuario por email."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, nombre, email, password_hash, activo, ubicacion FROM users WHERE email = %s",
        (email,),
    )
    user = cursor.fetchone()
    conn.close()

    return dict(user) if user else None

def get_user_by_id(user_id: int):
    """Obtiene un usuario por ID."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, nombre, email, fecha_registro, ubicacion, activo FROM users WHERE id = %s",
        (user_id,),
    )
    user = cursor.fetchone()
    conn.close()

    return dict(user) if user else None

def create_subscription(user_id: int, membresia_id: int = 1):
    """Crea una suscripción para el usuario."""
    from datetime import timedelta

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT duracion_dias FROM membresias WHERE id = %s", (membresia_id,))
    plan = cursor.fetchone()

    if plan:
        fecha_inicio = datetime.now().date()
        fecha_fin = fecha_inicio + timedelta(days=plan["duracion_dias"])

        cursor.execute(
            """
            INSERT INTO suscripciones (user_id, membresia_id, fecha_inicio, fecha_fin)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, membresia_id, fecha_inicio, fecha_fin),
        )

        conn.commit()
        conn.close()
        return True

    conn.close()
    return False

def register_attendance(user_id: int, sede: str):
    """Registra la asistencia de un usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO asistencia (user_id, sede) VALUES (%s, %s)",
        (user_id, sede),
    )

    conn.commit()
    conn.close()
    return True

def get_attendance_count(user_id: int):
    """Obtiene el conteo de asistencias de un usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS count FROM asistencia WHERE user_id = %s", (user_id,))
    count = cursor.fetchone()["count"]
    conn.close()

    return count

def get_user_subscription(user_id: int):
    """Obtiene la suscripción activa de un usuario"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT m.nombre, s.fecha_inicio, s.fecha_fin, s.estado
        FROM suscripciones s
        JOIN membresias m ON s.membresia_id = m.id
        WHERE s.user_id = %s AND s.estado = 'activa'
    """, (user_id,))
    
    subscription = cursor.fetchone()
    conn.close()
    
    return dict(subscription) if subscription else None