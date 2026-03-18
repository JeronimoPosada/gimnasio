import sqlite3
from config import DB_FILE
from datetime import datetime

def get_db_connection():
    """Crea y retorna una conexión a la base de datos"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inicializa todas las tablas de la base de datos"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabla de usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
            activo BOOLEAN DEFAULT 1,
            ubicacion TEXT
        )
    """)
    
    # Tabla de membresías
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS membresias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            precio REAL NOT NULL,
            duracion_dias INTEGER DEFAULT 30,
            activo BOOLEAN DEFAULT 1
        )
    """)
    
    # Tabla de suscripciones
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suscripciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            membresia_id INTEGER NOT NULL,
            fecha_inicio DATE NOT NULL,
            fecha_fin DATE NOT NULL,
            estado TEXT DEFAULT 'activa',
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (membresia_id) REFERENCES membresias(id)
        )
    """)
    
    # Tabla de asistencia
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS asistencia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            fecha_entrada DATETIME DEFAULT CURRENT_TIMESTAMP,
            fecha_salida DATETIME,
            sede TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    # Tabla de sedes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sedes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT,
            telefono TEXT,
            activo BOOLEAN DEFAULT 1
        )
    """)
    
    # Insertar datos por defecto
    _insert_default_data(cursor)
    
    conn.commit()
    conn.close()

def _insert_default_data(cursor):
    """Inserta datos iniciales si no existen"""
    # Planes
    planes = [
        ('Espartano Básico', 'Acceso a sala de pesas', 29.99, 30),
        ('Guerrero Premium', 'Acceso completo + clases grupales', 49.99, 30),
        ('Legionario VIP', 'Todo incluido + entrenador personal', 79.99, 30)
    ]
    
    for plan in planes:
        cursor.execute("""
            INSERT OR IGNORE INTO membresias (nombre, descripcion, precio, duracion_dias)
            VALUES (?, ?, ?, ?)
        """, plan)
    
    # Sedes
    from config import SEDES
    for sede in SEDES:
        cursor.execute("""
            INSERT OR IGNORE INTO sedes (nombre) VALUES (?)
        """, (sede,))

# Funciones CRUD para usuarios
def create_user(nombre: str, email: str, password_hash: str, ubicacion: str = None):
    """Crea un nuevo usuario"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO users (nombre, email, password_hash, ubicacion) VALUES (?, ?, ?, ?)",
            (nombre, email, password_hash, ubicacion)
        )
        conn.commit()
        user_id = cursor.lastrowid
        return user_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_email(email: str):
    """Obtiene un usuario por email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, nombre, email, password_hash, activo, ubicacion FROM users WHERE email = ?",
        (email,)
    )
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None

def get_user_by_id(user_id: int):
    """Obtiene un usuario por ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, nombre, email, fecha_registro, ubicacion, activo FROM users WHERE id = ?",
        (user_id,)
    )
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None

def create_subscription(user_id: int, membresia_id: int = 1):
    """Crea una suscripción para el usuario"""
    from datetime import timedelta
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT duracion_dias FROM membresias WHERE id = ?", (membresia_id,))
    plan = cursor.fetchone()
    
    if plan:
        fecha_inicio = datetime.now().date()
        fecha_fin = fecha_inicio + timedelta(days=plan[0])
        
        cursor.execute("""
            INSERT INTO suscripciones (user_id, membresia_id, fecha_inicio, fecha_fin)
            VALUES (?, ?, ?, ?)
        """, (user_id, membresia_id, fecha_inicio, fecha_fin))
        
        conn.commit()
        conn.close()
        return True
    
    conn.close()
    return False

def register_attendance(user_id: int, sede: str):
    """Registra la asistencia de un usuario"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO asistencia (user_id, sede) VALUES (?, ?)",
        (user_id, sede)
    )
    
    conn.commit()
    conn.close()
    return True

def get_attendance_count(user_id: int):
    """Obtiene el conteo de asistencias de un usuario"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM asistencia WHERE user_id = ?", (user_id,))
    count = cursor.fetchone()[0]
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
        WHERE s.user_id = ? AND s.estado = 'activa'
    """, (user_id,))
    
    subscription = cursor.fetchone()
    conn.close()
    
    return dict(subscription) if subscription else None