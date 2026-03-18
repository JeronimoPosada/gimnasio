from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserRegister(BaseModel):
    """Modelo para registro de usuario"""
    nombre: str
    email: EmailStr
    password: str
    ubicacion: Optional[str] = None

class UserLogin(BaseModel):
    """Modelo para login"""
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """Modelo de respuesta de usuario"""
    id: int
    nombre: str
    email: str
    ubicacion: Optional[str] = None
    fecha_registro: Optional[datetime] = None

class SubscriptionResponse(BaseModel):
    """Modelo de respuesta de suscripción"""
    nombre: str
    fecha_inicio: str
    fecha_fin: str
    estado: str