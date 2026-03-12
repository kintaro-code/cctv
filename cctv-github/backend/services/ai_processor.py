#!/usr/bin/env python3
"""
Procesador de IA para CCTV
Reconocimiento facial, LPR, detección de armas, comportamiento sospechoso
"""

import os
import logging
import numpy as np
import cv2
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import json
import sqlite3
from pathlib import Path

# Configuración de logging
logger = logging.getLogger(__name__)

@dataclass
class DetectionResult:
    """Resultado de detección de IA"""
    label: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x, y, w, h
    metadata: Dict[str, Any] = None

@dataclass
class FaceRecognitionResult:
    """Resultado de reconocimiento facial"""
    name: str
    person_id: str
    confidence: float
    bbox: Tuple[int, int, int, int]
    encoding: np.ndarray = None

@dataclass
class LPRResult:
    """Resultado de reconocimiento de placas"""
    plate_number: str
    confidence: float
    bbox: Tuple[int, int, int, int]
    vehicle_type: str = None
    vehicle_color: str = None
    plate_image: np.ndarray = None
    vehicle_image: np.ndarray = None

class AIProcessor:
    """Procesador principal de IA para CCTV"""
    
    def __init__(self, models_path: str = "/opt/cctv-system/models"):
        self.models_path = Path(models_path)
        self.models_path.mkdir(parents=True, exist_ok=True)
        
        # Cargar modelos
        self.face_detector = None
        self.face_recognizer = None
        self.plate_detector = None
        self.plate_ocr = None
        self.weapon_detector = None
        self.behavior_analyzer = None
        self.object_detector = None
        
        # Base de datos de rostros conocidos
        self.known_faces_db = os.path.join(models_path, "known_faces.db")
        self._init_face_db()
        
        # Cargar modelos
        self._load_models()
        
        logger.info("AI Processor inicializado")
    
    def _init_face_db(self):
        """Inicializar base de datos de rostros"""
        conn = sqlite3.connect(self.known_faces_db)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS known_faces (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                encoding BLOB NOT NULL,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
    
    def _load_models(self):
        """Cargar modelos de IA"""
        try:
            # Detector de rostros (OpenCV DNN)
            face_proto = str(self.models_path / "deploy.prototxt")
            face_model = str(self.models_path / "res10_300x300_ssd_iter_140000.caffemodel")
            
            if os.path.exists(face_proto) and os.path.exists(face_model):
                self.face_detector = cv2.dnn.readNet(face_model, face_proto)
                logger.info("Detector de rostros cargado")
            else:
                # Usar Haar Cascade como fallback
                self.face_detector = cv2.CascadeClassifier(
                    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
                )
                logger.info("Detector de rostros (Haar) cargado")
            
            # Detector de objetos YOLO
            yolo_cfg = str(self.models_path / "yolov4.cfg")
            yolo_weights = str(self.models_path / "yolov4.weights")
            
            if os.path.exists(yolo_cfg) and os.path.exists(yolo_weights):
                self.object_detector = cv2.dnn.readNet(yolo_weights, yolo_cfg)
                
                # Cargar clases COCO
                classes_file = str(self.models_path / "coco.names")
                if os.path.exists(classes_file):
                    with open(classes_file, 'r') as f:
                        self.object_classes = [line.strip() for line in f.readlines()]
                
                logger.info("Detector de objetos YOLO cargado")
            
            # Detector de placas (modelo personalizado o EasyOCR)
            try:
                import easyocr
                self.plate_ocr = easyocr.Reader(['en'], gpu=False)
                logger.info("OCR para placas cargado")
            except ImportError:
                logger.warning("EasyOCR no disponible")
            
            # Detector de armas (modelo personalizado)
            weapon_cfg = str(self.models_path / "weapon_yolov4.cfg")
            weapon_weights = str(self.models_path / "weapon_yolov4.weights")
            
            if os.path.exists(weapon_cfg) and os.path.exists(weapon_weights):
                self.weapon_detector = cv2.dnn.readNet(weapon_weights, weapon_cfg)
                logger.info("Detector de armas cargado")
            
            logger.info("Todos los modelos cargados exitosamente")
            
        except Exception as e:
            logger.error(f"Error cargando modelos: {e}")
    
    # ============== RECONOCIMIENTO FACIAL ==============
    
    def detect_faces(self, frame: np.ndarray) -> List[DetectionResult]:
        """Detectar rostros en un frame"""
        faces = []
        h, w = frame.shape[:2]
        
        try:
            if isinstance(self.face_detector, cv2.dnn.Net):
                # Usar DNN
                blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 1.0,
                                            (300, 300), (104.0, 177.0, 123.0))
                self.face_detector.setInput(blob)
                detections = self.face_detector.forward()
                
                for i in range(detections.shape[2]):
                    confidence = detections[0, 0, i, 2]
                    if confidence > 0.5:
                        box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                        x1, y1, x2, y2 = box.astype(int)
                        faces.append(DetectionResult(
                            label="face",
                            confidence=float(confidence),
                            bbox=(x1, y1, x2-x1, y2-y1)
                        ))
            else:
                # Usar Haar Cascade
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                detected = self.face_detector.detectMultiScale(gray, 1.1, 4)
                
                for (x, y, w, h) in detected:
                    faces.append(DetectionResult(
                        label="face",
                        confidence=0.8,
                        bbox=(x, y, w, h)
                    ))
        
        except Exception as e:
            logger.error(f"Error en detección facial: {e}")
        
        return faces
    
    def recognize_face(self, face_image: np.ndarray) -> Optional[FaceRecognitionResult]:
        """Reconocer un rostro específico"""
        try:
            # Obtener encoding del rostro
            face_encoding = self._get_face_encoding(face_image)
            
            if face_encoding is None:
                return None
            
            # Comparar con base de datos
            conn = sqlite3.connect(self.known_faces_db)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, encoding FROM known_faces")
            
            best_match = None
            best_confidence = 0
            
            for row in cursor.fetchall():
                person_id, name, stored_encoding = row
                stored_encoding = np.frombuffer(stored_encoding, dtype=np.float64)
                
                # Calcular distancia
                distance = np.linalg.norm(face_encoding - stored_encoding)
                confidence = max(0, 1 - distance)
                
                if confidence > 0.6 and confidence > best_confidence:
                    best_match = FaceRecognitionResult(
                        name=name,
                        person_id=person_id,
                        confidence=confidence,
                        bbox=(0, 0, face_image.shape[1], face_image.shape[0]),
                        encoding=face_encoding
                    )
                    best_confidence = confidence
            
            conn.close()
            return best_match
            
        except Exception as e:
            logger.error(f"Error en reconocimiento facial: {e}")
            return None
    
    def _get_face_encoding(self, face_image: np.ndarray) -> Optional[np.ndarray]:
        """Extraer características del rostro"""
        try:
            # Implementación simplificada - en producción usar face_recognition o similar
            gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            resized = cv2.resize(gray, (128, 128))
            
            # Usar HOG como características simples
            hog = cv2.HOGDescriptor((128, 128), (16, 16), (8, 8), (8, 8), 9)
            features = hog.compute(resized)
            
            return features.flatten()
        
        except Exception as e:
            logger.error(f"Error extrayendo encoding: {e}")
            return None
    
    def register_face(self, name: str, face_image: np.ndarray, metadata: dict = None) -> str:
        """Registrar un nuevo rostro en la base de datos"""
        try:
            face_encoding = self._get_face_encoding(face_image)
            
            if face_encoding is None:
                raise ValueError("No se pudo extraer características del rostro")
            
            person_id = f"person_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            conn = sqlite3.connect(self.known_faces_db)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO known_faces (id, name, encoding, metadata) VALUES (?, ?, ?, ?)",
                (person_id, name, face_encoding.tobytes(), json.dumps(metadata) if metadata else None)
            )
            conn.commit()
            conn.close()
            
            logger.info(f"Rostro registrado: {name} (ID: {person_id})")
            return person_id
            
        except Exception as e:
            logger.error(f"Error registrando rostro: {e}")
            raise
    
    # ============== RECONOCIMIENTO DE PLACAS (LPR) ==============
    
    def detect_plate(self, frame: np.ndarray) -> List[LPRResult]:
        """Detectar y leer placas vehiculares"""
        plates = []
        
        try:
            # Preprocesamiento
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detección de contornos de placas (simplificado)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            
            contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / float(h)
                
                # Filtrar por proporción típica de placas (2-5)
                if 2 < aspect_ratio < 5 and w > 80 and h > 20:
                    plate_roi = frame[y:y+h, x:x+w]
                    
                    # OCR con EasyOCR si está disponible
                    if self.plate_ocr:
                        result = self.plate_ocr.readtext(plate_roi)
                        if result:
                            text = result[0][1]
                            confidence = result[0][2]
                            
                            # Filtrar caracteres no válidos
                            plate_text = ''.join(c for c in text if c.isalnum()).upper()
                            
                            if len(plate_text) >= 5:
                                plates.append(LPRResult(
                                    plate_number=plate_text,
                                    confidence=confidence,
                                    bbox=(x, y, w, h),
                                    plate_image=plate_roi,
                                    vehicle_image=frame
                                ))
            
            return plates
            
        except Exception as e:
            logger.error(f"Error en detección de placas: {e}")
            return []
    
    # ============== DETECCIÓN DE ARMAS ==============
    
    def detect_weapons(self, frame: np.ndarray) -> List[DetectionResult]:
        """Detectar armas en el frame"""
        weapons = []
        
        try:
            if self.weapon_detector is None:
                # Usar detector de objetos general como fallback
                return self._detect_objects(frame, target_classes=["knife", "gun", "weapon"])
            
            # Detección específica de armas
            blob = cv2.dnn.blobFromImage(frame, 1/255.0, (416, 416), swapRB=True, crop=False)
            self.weapon_detector.setInput(blob)
            outputs = self.weapon_detector.forward(self._get_output_layers(self.weapon_detector))
            
            h, w = frame.shape[:2]
            
            for output in outputs:
                for detection in output:
                    scores = detection[5:]
                    class_id = np.argmax(scores)
                    confidence = scores[class_id]
                    
                    if confidence > 0.5:
                        center_x = int(detection[0] * w)
                        center_y = int(detection[1] * h)
                        width = int(detection[2] * w)
                        height = int(detection[3] * h)
                        x = int(center_x - width / 2)
                        y = int(center_y - height / 2)
                        
                        weapons.append(DetectionResult(
                            label="weapon",
                            confidence=float(confidence),
                            bbox=(x, y, width, height),
                            metadata={"class_id": class_id}
                        ))
            
            return weapons
            
        except Exception as e:
            logger.error(f"Error en detección de armas: {e}")
            return []
    
    # ============== DETECCIÓN DE OBJETOS ==============
    
    def _detect_objects(self, frame: np.ndarray, target_classes: List[str] = None) -> List[DetectionResult]:
        """Detección general de objetos"""
        detections = []
        
        try:
            if self.object_detector is None:
                return detections
            
            blob = cv2.dnn.blobFromImage(frame, 1/255.0, (416, 416), swapRB=True, crop=False)
            self.object_detector.setInput(blob)
            outputs = self.object_detector.forward(self._get_output_layers(self.object_detector))
            
            h, w = frame.shape[:2]
            
            for output in outputs:
                for detection in output:
                    scores = detection[5:]
                    class_id = np.argmax(scores)
                    confidence = scores[class_id]
                    
                    if confidence > 0.5:
                        label = self.object_classes[class_id] if hasattr(self, 'object_classes') else f"class_{class_id}"
                        
                        if target_classes and label not in target_classes:
                            continue
                        
                        center_x = int(detection[0] * w)
                        center_y = int(detection[1] * h)
                        width = int(detection[2] * w)
                        height = int(detection[3] * h)
                        x = int(center_x - width / 2)
                        y = int(center_y - height / 2)
                        
                        detections.append(DetectionResult(
                            label=label,
                            confidence=float(confidence),
                            bbox=(x, y, width, height)
                        ))
            
            return detections
            
        except Exception as e:
            logger.error(f"Error en detección de objetos: {e}")
            return []
    
    def _get_output_layers(self, net):
        """Obtener capas de salida de la red"""
        layer_names = net.getLayerNames()
        return [layer_names[i - 1] for i in net.getUnconnectedOutLayers()]
    
    # ============== ANÁLISIS DE COMPORTAMIENTO ==============
    
    def analyze_behavior(self, frame: np.ndarray, tracks: List[Dict]) -> List[DetectionResult]:
        """Analizar comportamiento sospechoso"""
        suspicious = []
        
        try:
            # Análisis de movimiento anormal
            for track in tracks:
                # Detectar movimientos rápidos o erráticos
                velocity = track.get('velocity', 0)
                direction_changes = track.get('direction_changes', 0)
                
                if velocity > 50 or direction_changes > 5:
                    suspicious.append(DetectionResult(
                        label="suspicious_movement",
                        confidence=0.7,
                        bbox=track.get('bbox', (0, 0, 0, 0)),
                        metadata={
                            "velocity": velocity,
                            "direction_changes": direction_changes
                        }
                    ))
            
            # Detección de agrupaciones sospechosas
            # (múltiples personas en un área pequeña)
            
            # Detección de objetos abandonados
            # (objetos estacionarios por mucho tiempo)
            
            return suspicious
            
        except Exception as e:
            logger.error(f"Error en análisis de comportamiento: {e}")
            return []
    
    # ============== PROCESAMIENTO PRINCIPAL ==============
    
    def process_frame(self, frame: np.ndarray, camera_id: str, 
                     enabled_features: List[str] = None) -> Dict:
        """Procesar un frame completo con todas las funciones de IA habilitadas"""
        
        if enabled_features is None:
            enabled_features = ["face_recognition", "lpr", "object_detection"]
        
        results = {
            "camera_id": camera_id,
            "timestamp": datetime.now().isoformat(),
            "faces": [],
            "plates": [],
            "weapons": [],
            "objects": [],
            "suspicious_behavior": [],
            "processed_frame": None
        }
        
        try:
            # Reconocimiento facial
            if "face_recognition" in enabled_features:
                faces = self.detect_faces(frame)
                for face in faces:
                    x, y, w, h = face.bbox
                    face_roi = frame[y:y+h, x:x+w]
                    recognition = self.recognize_face(face_roi)
                    
                    if recognition:
                        results["faces"].append({
                            "name": recognition.name,
                            "person_id": recognition.person_id,
                            "confidence": recognition.confidence,
                            "bbox": face.bbox
                        })
                    else:
                        results["faces"].append({
                            "name": "unknown",
                            "confidence": face.confidence,
                            "bbox": face.bbox
                        })
            
            # Reconocimiento de placas
            if "lpr" in enabled_features:
                plates = self.detect_plate(frame)
                for plate in plates:
                    results["plates"].append({
                        "plate_number": plate.plate_number,
                        "confidence": plate.confidence,
                        "bbox": plate.bbox
                    })
            
            # Detección de armas
            if "weapon_detection" in enabled_features:
                weapons = self.detect_weapons(frame)
                for weapon in weapons:
                    results["weapons"].append({
                        "label": weapon.label,
                        "confidence": weapon.confidence,
                        "bbox": weapon.bbox
                    })
            
            # Detección de objetos general
            if "object_detection" in enabled_features:
                objects = self._detect_objects(frame)
                for obj in objects:
                    results["objects"].append({
                        "label": obj.label,
                        "confidence": obj.confidence,
                        "bbox": obj.bbox
                    })
            
            # Análisis de comportamiento
            if "behavior_analysis" in enabled_features:
                # Requiere tracking previo
                tracks = []  # Obtener de tracker
                suspicious = self.analyze_behavior(frame, tracks)
                for behavior in suspicious:
                    results["suspicious_behavior"].append({
                        "label": behavior.label,
                        "confidence": behavior.confidence,
                        "bbox": behavior.bbox,
                        "metadata": behavior.metadata
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Error procesando frame: {e}")
            return results

# Instancia global del procesador
ai_processor = AIProcessor()
