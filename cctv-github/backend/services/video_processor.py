#!/usr/bin/env python3
"""
Procesador de Video para CCTV Command Center Pro
Gestiona la captura, grabación y streaming de video desde cámaras
"""

import asyncio
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass

import cv2
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/cctv-system/video_processor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class CameraConfig:
    """Configuración de una cámara"""
    id: str
    name: str
    stream_url: str
    protocol: str = 'rtsp'
    resolution: str = '1920x1080'
    fps: int = 25
    codec: str = 'H264'
    recording_enabled: bool = True
    ai_enabled: bool = False
    ai_features: List[str] = None
    storage_path: str = '/var/lib/cctv-system/recordings'

@dataclass
class VideoFrame:
    """Frame de video con metadatos"""
    data: np.ndarray
    timestamp: datetime
    camera_id: str
    frame_number: int

class VideoCapture:
    """Captura de video desde cámara con reconexión automática"""
    
    def __init__(self, config: CameraConfig):
        self.config = config
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_connected = False
        self.last_frame: Optional[np.ndarray] = None
        self.frame_count = 0
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 10
        
    def connect(self) -> bool:
        """Conectar a la cámara"""
        try:
            if self.cap is not None:
                self.cap.release()
            
            self.cap = cv2.VideoCapture(self.config.stream_url)
            
            # Configurar buffer
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Configurar resolución
            width, height = map(int, self.config.resolution.split('x'))
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            self.cap.set(cv2.CAP_PROP_FPS, self.config.fps)
            
            # Verificar conexión
            ret, frame = self.cap.read()
            if ret:
                self.is_connected = True
                self.reconnect_attempts = 0
                logger.info(f"Cámara {self.config.name} conectada")
                return True
            else:
                logger.warning(f"No se pudo leer frame de {self.config.name}")
                return False
                
        except Exception as e:
            logger.error(f"Error conectando a cámara {self.config.name}: {e}")
            return False
    
    def read(self) -> Optional[np.ndarray]:
        """Leer frame de la cámara"""
        if not self.is_connected or self.cap is None:
            if self.reconnect_attempts < self.max_reconnect_attempts:
                self.reconnect_attempts += 1
                logger.info(f"Intentando reconectar a {self.config.name} (intento {self.reconnect_attempts})")
                if self.connect():
                    self.reconnect_attempts = 0
                else:
                    time.sleep(5)
            return self.last_frame
        
        ret, frame = self.cap.read()
        
        if ret:
            self.last_frame = frame
            self.frame_count += 1
            self.reconnect_attempts = 0
            return frame
        else:
            logger.warning(f"Pérdida de señal en {self.config.name}")
            self.is_connected = False
            return self.last_frame
    
    def release(self):
        """Liberar recursos"""
        if self.cap:
            self.cap.release()
        self.is_connected = False
        logger.info(f"Cámara {self.config.name} desconectada")

class VideoRecorder:
    """Grabador de video con segmentación"""
    
    def __init__(self, config: CameraConfig):
        self.config = config
        self.writer: Optional[cv2.VideoWriter] = None
        self.current_file: Optional[str] = None
        self.segment_start_time: Optional[datetime] = None
        self.segment_duration = 300  # 5 minutos por segmento
        self.frame_count = 0
        
    def start_recording(self) -> bool:
        """Iniciar grabación"""
        try:
            # Crear directorio si no existe
            recording_dir = Path(self.config.storage_path) / self.config.id
            recording_dir.mkdir(parents=True, exist_ok=True)
            
            # Generar nombre de archivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            self.current_file = str(recording_dir / f"{self.config.id}_{timestamp}.mp4")
            
            # Configurar codec
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            width, height = map(int, self.config.resolution.split('x'))
            
            self.writer = cv2.VideoWriter(
                self.current_file,
                fourcc,
                self.config.fps,
                (width, height)
            )
            
            self.segment_start_time = datetime.now()
            self.frame_count = 0
            
            logger.info(f"Grabación iniciada: {self.current_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error iniciando grabación: {e}")
            return False
    
    def write_frame(self, frame: np.ndarray) -> bool:
        """Escribir frame en el archivo"""
        if self.writer is None:
            return False
        
        try:
            # Verificar si necesitamos nuevo segmento
            if self.segment_start_time:
                elapsed = (datetime.now() - self.segment_start_time).total_seconds()
                if elapsed >= self.segment_duration:
                    self.stop_recording()
                    return self.start_recording() and self.write_frame(frame)
            
            self.writer.write(frame)
            self.frame_count += 1
            return True
            
        except Exception as e:
            logger.error(f"Error escribiendo frame: {e}")
            return False
    
    def stop_recording(self):
        """Detener grabación"""
        if self.writer:
            self.writer.release()
            self.writer = None
            
            # Log de estadísticas
            duration = (datetime.now() - self.segment_start_time).total_seconds() if self.segment_start_time else 0
            logger.info(f"Grabación detenida: {self.current_file} ({self.frame_count} frames, {duration:.1f}s)")
            
            self.current_file = None
            self.segment_start_time = None
            self.frame_count = 0

class StreamServer:
    """Servidor de streaming WebSocket para cámaras"""
    
    def __init__(self):
        self.clients: Dict[str, List] = {}  # camera_id -> list of websockets
        self.lock = threading.Lock()
    
    def add_client(self, camera_id: str, websocket):
        """Agregar cliente a una cámara"""
        with self.lock:
            if camera_id not in self.clients:
                self.clients[camera_id] = []
            self.clients[camera_id].append(websocket)
    
    def remove_client(self, camera_id: str, websocket):
        """Remover cliente de una cámara"""
        with self.lock:
            if camera_id in self.clients:
                self.clients[camera_id] = [w for w in self.clients[camera_id] if w != websocket]
    
    async def broadcast_frame(self, camera_id: str, frame: np.ndarray):
        """Transmitir frame a todos los clientes de una cámara"""
        if camera_id not in self.clients:
            return
        
        # Codificar frame como JPEG
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        frame_bytes = buffer.tobytes()
        
        # Enviar a todos los clientes
        disconnected = []
        for websocket in self.clients[camera_id]:
            try:
                await websocket.send_bytes(frame_bytes)
            except:
                disconnected.append(websocket)
        
        # Limpiar clientes desconectados
        for ws in disconnected:
            self.remove_client(camera_id, ws)

class VideoProcessor:
    """Procesador principal de video"""
    
    def __init__(self):
        self.cameras: Dict[str, VideoCapture] = {}
        self.recorders: Dict[str, VideoRecorder] = {}
        self.stream_server = StreamServer()
        self.ai_processor = None
        self.running = False
        self.executor = ThreadPoolExecutor(max_workers=10)
        
        # Cargar configuración
        self.load_cameras()
        
        # Inicializar IA si está disponible
        try:
            from services.ai_processor import ai_processor
            self.ai_processor = ai_processor
            logger.info("Procesador de IA cargado")
        except Exception as e:
            logger.warning(f"No se pudo cargar procesador de IA: {e}")
    
    def load_cameras(self):
        """Cargar configuración de cámaras desde base de datos"""
        try:
            # En producción, cargar desde PostgreSQL
            # Por ahora, usar configuración de ejemplo
            sample_cameras = [
                CameraConfig(
                    id='cam-001',
                    name='Entrada Principal',
                    stream_url='rtsp://admin:admin@192.168.1.100:554/stream1',
                    ai_enabled=True,
                    ai_features=['face_recognition', 'lpr']
                ),
                CameraConfig(
                    id='cam-002',
                    name='Estacionamiento',
                    stream_url='rtsp://admin:admin@192.168.1.101:554/stream1',
                    ai_enabled=True,
                    ai_features=['lpr', 'object_detection']
                ),
            ]
            
            for config in sample_cameras:
                self.add_camera(config)
                
        except Exception as e:
            logger.error(f"Error cargando cámaras: {e}")
    
    def add_camera(self, config: CameraConfig) -> bool:
        """Agregar cámara al procesador"""
        try:
            # Crear capturador
            capture = VideoCapture(config)
            if capture.connect():
                self.cameras[config.id] = capture
                
                # Crear grabador si está habilitado
                if config.recording_enabled:
                    recorder = VideoRecorder(config)
                    if recorder.start_recording():
                        self.recorders[config.id] = recorder
                
                logger.info(f"Cámara {config.name} agregada al procesador")
                return True
            else:
                logger.error(f"No se pudo conectar a cámara {config.name}")
                return False
                
        except Exception as e:
            logger.error(f"Error agregando cámara {config.name}: {e}")
            return False
    
    def remove_camera(self, camera_id: str):
        """Remover cámara del procesador"""
        if camera_id in self.cameras:
            self.cameras[camera_id].release()
            del self.cameras[camera_id]
            
        if camera_id in self.recorders:
            self.recorders[camera_id].stop_recording()
            del self.recorders[camera_id]
        
        logger.info(f"Cámara {camera_id} removida")
    
    def process_camera(self, camera_id: str):
        """Procesar frames de una cámara"""
        if camera_id not in self.cameras:
            return
        
        capture = self.cameras[camera_id]
        config = capture.config
        
        # Leer frame
        frame = capture.read()
        if frame is None:
            return
        
        # Grabar si está habilitado
        if camera_id in self.recorders:
            self.recorders[camera_id].write_frame(frame)
        
        # Procesar con IA si está habilitado
        if config.ai_enabled and self.ai_processor:
            try:
                ai_results = self.ai_processor.process_frame(
                    frame, 
                    camera_id, 
                    enabled_features=config.ai_features
                )
                
                # Dibujar resultados en el frame
                frame = self.draw_ai_results(frame, ai_results)
                
            except Exception as e:
                logger.error(f"Error en procesamiento de IA: {e}")
        
        # Actualizar frame para streaming
        capture.last_frame = frame
    
    def draw_ai_results(self, frame: np.ndarray, results: dict) -> np.ndarray:
        """Dibujar resultados de IA en el frame"""
        output = frame.copy()
        
        # Dibujar detecciones faciales
        for face in results.get('faces', []):
            x, y, w, h = face['bbox']
            name = face.get('name', 'Unknown')
            confidence = face.get('confidence', 0)
            
            color = (0, 255, 0) if name != 'unknown' else (0, 165, 255)
            cv2.rectangle(output, (x, y), (x+w, y+h), color, 2)
            cv2.putText(output, f"{name} ({confidence:.2f})", (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Dibujar placas detectadas
        for plate in results.get('plates', []):
            x, y, w, h = plate['bbox']
            plate_number = plate.get('plate_number', '')
            confidence = plate.get('confidence', 0)
            
            cv2.rectangle(output, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(output, f"{plate_number} ({confidence:.2f})", (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Dibujar armas detectadas
        for weapon in results.get('weapons', []):
            x, y, w, h = weapon['bbox']
            
            cv2.rectangle(output, (x, y), (x+w, y+h), (0, 0, 255), 3)
            cv2.putText(output, "ARMA DETECTADA", (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        return output
    
    async def run(self):
        """Ejecutar bucle principal de procesamiento"""
        self.running = True
        logger.info("Video Processor iniciado")
        
        while self.running:
            # Procesar todas las cámaras en paralelo
            futures = []
            for camera_id in self.cameras:
                future = self.executor.submit(self.process_camera, camera_id)
                futures.append(future)
            
            # Esperar a que terminen
            for future in futures:
                try:
                    future.result(timeout=1.0)
                except:
                    pass
            
            # Controlar FPS
            await asyncio.sleep(0.033)  # ~30 FPS
    
    def stop(self):
        """Detener procesador"""
        self.running = False
        
        # Detener grabaciones
        for recorder in self.recorders.values():
            recorder.stop_recording()
        
        # Liberar cámaras
        for capture in self.cameras.values():
            capture.release()
        
        self.executor.shutdown(wait=True)
        logger.info("Video Processor detenido")

# Instancia global
video_processor = VideoProcessor()

# Función principal
async def main():
    try:
        await video_processor.run()
    except KeyboardInterrupt:
        logger.info("Señal de interrupción recibida")
    finally:
        video_processor.stop()

if __name__ == "__main__":
    asyncio.run(main())
