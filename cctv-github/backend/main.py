#!/usr/bin/env python3
"""
CCTV Command Center Pro - Backend Principal
Sistema de monitoreo CCTV con IA, reconocimiento facial, placas y más
"""

import asyncio
import json
import logging
import os
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, BackgroundTasks, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Boolean, Float, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import jwt
from passlib.context import CryptContext

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/cctv-system/backend.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuración de base de datos
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://cctv_user:cctv_pass@localhost/cctv_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Seguridad
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY", "cctv-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Modelos de base de datos
class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="operator")  # admin, operator, viewer
    permissions = Column(JSON, default=list)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String)
    device_type = Column(String)  # dvr, nvr, camera, ipc
    protocol = Column(String, default="rtsp")  # rtsp, onvif, http
    host = Column(String)
    port = Column(Integer)
    username = Column(String)
    password = Column(String)
    stream_url = Column(String)
    status = Column(String, default="offline")  # online, offline, error
    location = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    settings = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime)

class Camera(Base):
    __tablename__ = "cameras"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    device_id = Column(String, index=True)
    name = Column(String)
    channel = Column(Integer)
    resolution = Column(String, default="1920x1080")
    fps = Column(Integer, default=25)
    codec = Column(String, default="H264")
    status = Column(String, default="offline")
    ai_enabled = Column(Boolean, default=False)
    ai_features = Column(JSON, default=list)  # face_recognition, lpr, weapon_detection, behavior
    recording_enabled = Column(Boolean, default=True)
    recording_schedule = Column(JSON, default=dict)
    storage_path = Column(String)

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    camera_id = Column(String, index=True)
    alert_type = Column(String)  # motion, face, lpr, weapon, behavior, system
    severity = Column(String, default="low")  # low, medium, high, critical
    message = Column(Text)
    image_path = Column(String)
    video_path = Column(String)
    metadata = Column(JSON, default=dict)
    acknowledged = Column(Boolean, default=False)
    acknowledged_by = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Recording(Base):
    __tablename__ = "recordings"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    camera_id = Column(String, index=True)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    file_path = Column(String)
    file_size = Column(Integer)
    duration = Column(Integer)  # segundos
    event_type = Column(String, default="scheduled")  # scheduled, motion, manual

class FaceRecognition(Base):
    __tablename__ = "face_recognition"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    camera_id = Column(String, index=True)
    person_name = Column(String)
    person_id = Column(String)
    confidence = Column(Float)
    image_path = Column(String)
    features = Column(JSON)  # vector de características
    created_at = Column(DateTime, default=datetime.utcnow)

class LPRRecord(Base):
    __tablename__ = "lpr_records"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    camera_id = Column(String, index=True)
    plate_number = Column(String, index=True)
    plate_image = Column(String)
    vehicle_image = Column(String)
    confidence = Column(Float)
    vehicle_type = Column(String)
    vehicle_color = Column(String)
    location = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class RouteTrace(Base):
    __tablename__ = "route_traces"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    plate_number = Column(String, index=True)
    camera_id = Column(String)
    location = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    image_path = Column(String)

class SystemConfig(Base):
    __tablename__ = "system_config"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    key = Column(String, unique=True, index=True)
    value = Column(JSON)
    updated_at = Column(DateTime, default=datetime.utcnow)

class DiskHealth(Base):
    __tablename__ = "disk_health"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    device_path = Column(String)
    model = Column(String)
    total_space = Column(Integer)  # bytes
    used_space = Column(Integer)
    temperature = Column(Integer)
    health_status = Column(String)  # good, warning, critical
    smart_data = Column(JSON)
    last_check = Column(DateTime, default=datetime.utcnow)

# Crear tablas
Base.metadata.create_all(bind=engine)

# Modelos Pydantic
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    role: str = "operator"

class UserLogin(BaseModel):
    username: str
    password: str

class DeviceCreate(BaseModel):
    name: str
    device_type: str
    protocol: str = "rtsp"
    host: str
    port: int
    username: str
    password: str
    location: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None

class CameraCreate(BaseModel):
    device_id: str
    name: str
    channel: int
    resolution: str = "1920x1080"
    fps: int = 25
    ai_enabled: bool = False
    ai_features: List[str] = []

class AlertCreate(BaseModel):
    camera_id: str
    alert_type: str
    severity: str = "low"
    message: str
    metadata: Dict = {}

class VideoSearchRequest(BaseModel):
    camera_ids: List[str]
    start_time: datetime
    end_time: datetime
    event_types: List[str] = []
    objects: List[str] = []
    search_query: Optional[str] = None

class AIQueryRequest(BaseModel):
    query: str
    context: Optional[str] = None
    language: str = "es"

# Dependency para obtener DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Funciones de autenticación
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Gestor de conexiones WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.camera_streams: Dict[str, Any] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")
    
    async def send_message(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            await connection.send_json(message)

manager = ConnectionManager()

# Inicialización de la aplicación
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Iniciando CCTV Command Center Pro...")
    
    # Crear usuario admin por defecto si no existe
    db = SessionLocal()
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin_user = User(
            username="admin",
            email="admin@cctv.local",
            hashed_password=get_password_hash("admin123"),
            full_name="Administrador",
            role="admin",
            permissions=["*"]
        )
        db.add(admin_user)
        db.commit()
        logger.info("Usuario admin creado por defecto")
    db.close()
    
    yield
    
    # Shutdown
    logger.info("Apagando CCTV Command Center Pro...")

app = FastAPI(
    title="CCTV Command Center Pro API",
    description="API completa para sistema de monitoreo CCTV con IA",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============== ENDPOINTS DE AUTENTICACIÓN ==============

@app.post("/api/auth/login")
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == user_data.username).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    
    user.last_login = datetime.utcnow()
    db.commit()
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role, "permissions": user.permissions},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "permissions": user.permissions
        }
    }

@app.post("/api/auth/register")
async def register(user_data: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores pueden crear usuarios")
    
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Usuario ya existe")
    
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        role=user_data.role,
        permissions=user_data.permissions if hasattr(user_data, 'permissions') else []
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {"message": "Usuario creado exitosamente", "user_id": new_user.id}

# ============== ENDPOINTS DE DISPOSITIVOS ==============

@app.get("/api/devices")
async def get_devices(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    devices = db.query(Device).all()
    return devices

@app.post("/api/devices")
async def create_device(device: DeviceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["admin", "operator"]:
        raise HTTPException(status_code=403, detail="Sin permisos")
    
    new_device = Device(**device.dict())
    db.add(new_device)
    db.commit()
    db.refresh(new_device)
    
    return {"message": "Dispositivo creado", "device_id": new_device.id}

@app.delete("/api/devices/{device_id}")
async def delete_device(device_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
    
    db.delete(device)
    db.commit()
    
    return {"message": "Dispositivo eliminado"}

# ============== ENDPOINTS DE CÁMARAS ==============

@app.get("/api/cameras")
async def get_cameras(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cameras = db.query(Camera).all()
    return cameras

@app.post("/api/cameras")
async def create_camera(camera: CameraCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["admin", "operator"]:
        raise HTTPException(status_code=403, detail="Sin permisos")
    
    new_camera = Camera(**camera.dict())
    db.add(new_camera)
    db.commit()
    db.refresh(new_camera)
    
    return {"message": "Cámara creada", "camera_id": new_camera.id}

@app.get("/api/cameras/{camera_id}/stream")
async def get_camera_stream(camera_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Cámara no encontrada")
    
    device = db.query(Device).filter(Device.id == camera.device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
    
    # Construir URL de stream
    stream_url = f"{device.protocol}://{device.username}:{device.password}@{device.host}:{device.port}/{camera.channel}"
    
    return {
        "camera_id": camera_id,
        "stream_url": stream_url,
        "ws_url": f"/ws/stream/{camera_id}"
    }

# ============== ENDPOINTS DE ALERTAS ==============

@app.get("/api/alerts")
async def get_alerts(
    skip: int = 0,
    limit: int = 100,
    acknowledged: Optional[bool] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Alert)
    
    if acknowledged is not None:
        query = query.filter(Alert.acknowledged == acknowledged)
    if severity:
        query = query.filter(Alert.severity == severity)
    
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts

@app.post("/api/alerts")
async def create_alert(alert: AlertCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_alert = Alert(**alert.dict())
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    
    # Notificar a todos los clientes conectados
    await manager.broadcast({
        "type": "alert",
        "data": {
            "id": new_alert.id,
            "alert_type": new_alert.alert_type,
            "severity": new_alert.severity,
            "message": new_alert.message,
            "created_at": new_alert.created_at.isoformat()
        }
    })
    
    return {"message": "Alerta creada", "alert_id": new_alert.id}

@app.put("/api/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    
    alert.acknowledged = True
    alert.acknowledged_by = current_user.username
    db.commit()
    
    return {"message": "Alerta reconocida"}

# ============== ENDPOINTS DE VIDEO WALL ==============

@app.get("/api/videowall/layouts")
async def get_videowall_layouts(current_user: User = Depends(get_current_user)):
    layouts = [
        {"id": "1x1", "name": "1x1", "grid": [1, 1], "max_cameras": 1},
        {"id": "2x2", "name": "2x2", "grid": [2, 2], "max_cameras": 4},
        {"id": "3x3", "name": "3x3", "grid": [3, 3], "max_cameras": 9},
        {"id": "4x4", "name": "4x4", "grid": [4, 4], "max_cameras": 16},
        {"id": "5x5", "name": "5x5", "grid": [5, 5], "max_cameras": 25},
        {"id": "6x6", "name": "6x6", "grid": [6, 6], "max_cameras": 36},
        {"id": "8x8", "name": "8x8", "grid": [8, 8], "max_cameras": 64},
        {"id": "11x12", "name": "11x12", "grid": [11, 12], "max_cameras": 128},
    ]
    return layouts

# ============== ENDPOINTS DE BÚSQUEDA INTELIGENTE ==============

@app.post("/api/search/video")
async def search_video(search: VideoSearchRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Recording).filter(
        Recording.camera_id.in_(search.camera_ids),
        Recording.start_time >= search.start_time,
        Recording.end_time <= search.end_time
    )
    
    if search.event_types:
        query = query.filter(Recording.event_type.in_(search.event_types))
    
    recordings = query.all()
    
    return {
        "total": len(recordings),
        "recordings": recordings
    }

@app.post("/api/search/ai")
async def ai_search(search: AIQueryRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Búsqueda inteligente usando procesamiento de lenguaje natural"""
    
    # Aquí se integraría con el agente de IA
    # Por ahora, respuesta simulada
    response = {
        "query": search.query,
        "language": search.language,
        "results": [],
        "suggestions": []
    }
    
    # Procesar consulta básica
    query_lower = search.query.lower()
    
    if "placa" in query_lower or "vehiculo" in query_lower:
        # Buscar registros LPR
        plates = db.query(LPRRecord).limit(10).all()
        response["results"] = [{"type": "lpr", "data": p} for p in plates]
    
    if "cara" in query_lower or "persona" in query_lower:
        # Buscar reconocimiento facial
        faces = db.query(FaceRecognition).limit(10).all()
        response["results"].extend([{"type": "face", "data": f} for f in faces])
    
    if "alerta" in query_lower or "evento" in query_lower:
        # Buscar alertas
        alerts = db.query(Alert).limit(10).all()
        response["results"].extend([{"type": "alert", "data": a} for a in alerts])
    
    return response

# ============== ENDPOINTS DE RUTAS/TRAZABILIDAD ==============

@app.get("/api/routes/{plate_number}")
async def get_route_trace(
    plate_number: str,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(RouteTrace).filter(RouteTrace.plate_number == plate_number)
    
    if start_time:
        query = query.filter(RouteTrace.timestamp >= start_time)
    if end_time:
        query = query.filter(RouteTrace.timestamp <= end_time)
    
    traces = query.order_by(RouteTrace.timestamp).all()
    
    return {
        "plate_number": plate_number,
        "total_points": len(traces),
        "route": traces
    }

# ============== ENDPOINTS DE SALUD DEL SISTEMA ==============

@app.get("/api/system/health")
async def system_health(current_user: User = Depends(get_current_user)):
    import psutil
    
    # Información del sistema
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "cpu": {
            "usage_percent": cpu_percent,
            "cores": psutil.cpu_count()
        },
        "memory": {
            "total": memory.total,
            "available": memory.available,
            "percent": memory.percent
        },
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": (disk.used / disk.total) * 100
        }
    }

@app.get("/api/system/disk-health")
async def disk_health(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    disks = db.query(DiskHealth).all()
    return disks

# ============== ENDPOINTS DE CONFIGURACIÓN ==============

@app.get("/api/config")
async def get_config(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    configs = db.query(SystemConfig).all()
    return {c.key: c.value for c in configs}

@app.put("/api/config/{key}")
async def update_config(key: str, value: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    if config:
        config.value = value
        config.updated_at = datetime.utcnow()
    else:
        config = SystemConfig(key=key, value=value)
        db.add(config)
    
    db.commit()
    return {"message": "Configuración actualizada"}

# ============== WEBSOCKETS ==============

@app.websocket("/ws/stream/{camera_id}")
async def websocket_stream(websocket: WebSocket, camera_id: str):
    await manager.connect(websocket, f"stream_{camera_id}_{uuid.uuid4()}")
    
    try:
        # Aquí se implementaría el streaming real de video
        # usando OpenCV para capturar frames y enviarlos por WebSocket
        
        while True:
            # Simulación de frames
            await asyncio.sleep(0.033)  # ~30 FPS
            
            # En producción, aquí se capturaría el frame real de la cámara
            frame_data = {
                "type": "frame",
                "camera_id": camera_id,
                "timestamp": datetime.utcnow().isoformat(),
                "data": None  # Base64 encoded frame
            }
            
            await websocket.send_json(frame_data)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket.client.host)

@app.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    client_id = f"alerts_{uuid.uuid4()}"
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # Mantener conexión viva y escuchar mensajes
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("action") == "ping":
                await websocket.send_json({"type": "pong"})
                
    except WebSocketDisconnect:
        manager.disconnect(client_id)

# ============== WEBSOCKET PARA AGENTE DE IA CON VOZ ==============

@app.websocket("/ws/ai-agent")
async def websocket_ai_agent(websocket: WebSocket):
    client_id = f"ai_agent_{uuid.uuid4()}"
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "voice_command":
                # Procesar comando de voz
                command = message.get("command", "")
                language = message.get("language", "es")
                
                # Respuesta del agente
                response = {
                    "type": "ai_response",
                    "text": f"Comando recibido: {command}",
                    "language": language,
                    "action": None
                }
                
                # Procesar comandos específicos
                if "cámara" in command.lower() or "camera" in command.lower():
                    response["text"] = "Mostrando cámaras disponibles"
                    response["action"] = "show_cameras"
                
                elif "alerta" in command.lower() or "alert" in command.lower():
                    response["text"] = "Mostrando alertas recientes"
                    response["action"] = "show_alerts"
                
                elif "grabación" in command.lower() or "recording" in command.lower():
                    response["text"] = "Abriendo panel de grabaciones"
                    response["action"] = "show_recordings"
                
                elif "buscar" in command.lower() or "search" in command.lower():
                    response["text"] = "Iniciando búsqueda inteligente"
                    response["action"] = "open_search"
                
                await websocket.send_json(response)
                
    except WebSocketDisconnect:
        manager.disconnect(client_id)

# ============== BACKGROUND TASKS ==============

async def monitor_cameras():
    """Tarea en segundo plano para monitorear estado de cámaras"""
    while True:
        try:
            db = SessionLocal()
            cameras = db.query(Camera).all()
            
            for camera in cameras:
                # Verificar conectividad
                # En producción, aquí se verificaría la conexión real
                pass
            
            db.close()
            await asyncio.sleep(30)  # Cada 30 segundos
        except Exception as e:
            logger.error(f"Error en monitoreo de cámaras: {e}")
            await asyncio.sleep(5)

async def cleanup_old_recordings():
    """Limpiar grabaciones antiguas según política de retención"""
    while True:
        try:
            # Implementar lógica de limpieza
            await asyncio.sleep(3600)  # Cada hora
        except Exception as e:
            logger.error(f"Error en limpieza de grabaciones: {e}")
            await asyncio.sleep(60)

# Iniciar tareas en segundo plano
@app.on_event("startup")
async def startup_background_tasks():
    asyncio.create_task(monitor_cameras())
    asyncio.create_task(cleanup_old_recordings())

# ============== MAIN ==============

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        ssl_keyfile="/opt/cctv-system/ssl/key.pem" if os.path.exists("/opt/cctv-system/ssl/key.pem") else None,
        ssl_certfile="/opt/cctv-system/ssl/cert.pem" if os.path.exists("/opt/cctv-system/ssl/cert.pem") else None
    )
