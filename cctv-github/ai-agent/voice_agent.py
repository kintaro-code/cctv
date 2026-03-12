#!/usr/bin/env python3
"""
Agente de IA con Voz para CCTV Command Center Pro
Procesamiento de lenguaje natural multilenguaje
Activación por comando de voz con respuesta hablada
"""

import os
import json
import logging
import asyncio
import numpy as np
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import wave
import io
import tempfile

# Configuración de logging
logger = logging.getLogger(__name__)

@dataclass
class VoiceCommand:
    """Comando de voz procesado"""
    text: str
    language: str
    confidence: float
    intent: str
    entities: Dict[str, Any]
    raw_audio: Optional[np.ndarray] = None

@dataclass
class AIResponse:
    """Respuesta del agente de IA"""
    text: str
    language: str
    action: Optional[str] = None
    data: Optional[Dict] = None
    audio_path: Optional[str] = None

class VoiceAIAgent:
    """
    Agente de IA con capacidades de voz multilenguaje
    Predomina español latinoamericano
    """
    
    SUPPORTED_LANGUAGES = {
        'es': 'Español Latinoamericano',
        'en': 'English',
        'pt': 'Português',
        'fr': 'Français'
    }
    
    # Comandos predefinidos por categoría
    COMMANDS = {
        'es': {
            'show_cameras': [
                'mostrar cámaras', 'ver cámaras', 'cámaras',
                'muestra las cámaras', 'quiero ver las cámaras',
                'abrir video wall', 'video wall'
            ],
            'show_alerts': [
                'mostrar alertas', 'ver alertas', 'alertas',
                'muestra las alertas', 'alarmas', 'notificaciones'
            ],
            'show_recordings': [
                'ver grabaciones', 'mostrar grabaciones', 'grabaciones',
                'videos guardados', 'reproducción'
            ],
            'search': [
                'buscar', 'buscar video', 'búsqueda inteligente',
                'encontrar', 'buscar persona', 'buscar vehículo'
            ],
            'show_map': [
                'mostrar mapa', 'ver mapa', 'mapa',
                'trazabilidad', 'ruta del vehículo'
            ],
            'system_status': [
                'estado del sistema', 'salud del sistema',
                'cómo está el sistema', 'monitoreo del sistema'
            ],
            'control_ptz': [
                'mover cámara', 'girar cámara', 'zoom',
                'controlar cámara', 'ptz'
            ],
            'create_backup': [
                'crear respaldo', 'backup', 'copia de seguridad',
                'respaldar sistema'
            ],
            'help': [
                'ayuda', 'tutorial', 'cómo usar',
                'instrucciones', 'guía'
            ],
            'switch_layout': [
                'cambiar diseño', 'nuevo layout', 'cambiar vista',
                'diseño de cámaras'
            ]
        },
        'en': {
            'show_cameras': [
                'show cameras', 'view cameras', 'cameras',
                'display cameras', 'open video wall'
            ],
            'show_alerts': [
                'show alerts', 'view alerts', 'alerts',
                'notifications', 'show alarms'
            ],
            'show_recordings': [
                'show recordings', 'view recordings', 'recordings',
                'saved videos', 'playback'
            ],
            'search': [
                'search', 'search video', 'smart search',
                'find', 'search person', 'search vehicle'
            ],
            'show_map': [
                'show map', 'view map', 'map',
                'trace route', 'vehicle route'
            ],
            'system_status': [
                'system status', 'system health',
                'how is the system', 'monitor system'
            ],
            'control_ptz': [
                'move camera', 'pan camera', 'zoom',
                'control camera', 'ptz'
            ],
            'create_backup': [
                'create backup', 'backup system',
                'backup now', 'system backup'
            ],
            'help': [
                'help', 'tutorial', 'how to use',
                'instructions', 'guide'
            ],
            'switch_layout': [
                'switch layout', 'new layout', 'change view',
                'camera layout'
            ]
        }
    }
    
    def __init__(self, models_path: str = "/opt/cctv-system/models"):
        self.models_path = Path(models_path)
        self.models_path.mkdir(parents=True, exist_ok=True)
        
        # Modelos de voz
        self.speech_recognizer = None
        self.tts_engine = None
        self.wake_word_detector = None
        
        # Estado del agente
        self.is_listening = False
        self.current_language = 'es'
        self.command_history: List[VoiceCommand] = []
        self.response_callbacks: List[Callable] = []
        
        # Palabras de activación
        self.wake_words = {
            'es': ['asistente', 'cctv', 'centro de comando', 'sistema'],
            'en': ['assistant', 'cctv', 'command center', 'system']
        }
        
        # Cargar modelos
        self._load_models()
        
        # Base de conocimiento para tutoriales
        self.knowledge_base = self._load_knowledge_base()
        
        logger.info("Voice AI Agent inicializado")
    
    def _load_models(self):
        """Cargar modelos de voz y NLP"""
        try:
            # Speech Recognition
            try:
                import speech_recognition as sr
                self.speech_recognizer = sr.Recognizer()
                self.speech_recognizer.energy_threshold = 300
                self.speech_recognizer.dynamic_energy_threshold = True
                logger.info("Speech recognition cargado")
            except ImportError:
                logger.warning("speech_recognition no disponible")
            
            # Text-to-Speech
            try:
                import pyttsx3
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
                self.tts_engine.setProperty('volume', 0.9)
                logger.info("TTS engine cargado")
            except ImportError:
                logger.warning("pyttsx3 no disponible")
            
            # Whisper para reconocimiento mejorado
            try:
                import whisper
                self.whisper_model = whisper.load_model("base")
                logger.info("Whisper model cargado")
            except ImportError:
                logger.warning("whisper no disponible")
                self.whisper_model = None
            
            # Vosk para reconocimiento offline
            try:
                from vosk import Model, KaldiRecognizer
                vosk_model_path = str(self.models_path / "vosk-model-es-0.42")
                if os.path.exists(vosk_model_path):
                    self.vosk_model = Model(vosk_model_path)
                    logger.info("Vosk model cargado")
                else:
                    self.vosk_model = None
            except ImportError:
                logger.warning("vosk no disponible")
                self.vosk_model = None
            
            # Transformers para NLP
            try:
                from transformers import pipeline
                self.nlp_pipeline = pipeline(
                    "zero-shot-classification",
                    model="facebook/bart-large-mnli"
                )
                logger.info("NLP pipeline cargado")
            except ImportError:
                logger.warning("transformers no disponible")
                self.nlp_pipeline = None
                
        except Exception as e:
            logger.error(f"Error cargando modelos: {e}")
    
    def _load_knowledge_base(self) -> Dict:
        """Cargar base de conocimiento para tutoriales"""
        return {
            'es': {
                'general': {
                    'description': 'CCTV Command Center Pro es un sistema avanzado de monitoreo con inteligencia artificial.',
                    'features': [
                        'Video Wall con hasta 128 cámaras simultáneas',
                        'Reconocimiento facial en tiempo real',
                        'Lectura automática de placas vehiculares',
                        'Detección de armas y comportamiento sospechoso',
                        'Búsqueda inteligente con IA',
                        'Trazabilidad de rutas de vehículos',
                        'Control de alarmas y sirenas',
                        'Análisis forense con reconstrucción 3D'
                    ]
                },
                'videowall': {
                    'description': 'El Video Wall permite visualizar múltiples cámaras simultáneamente.',
                    'layouts': [
                        '1x1: Una cámara a pantalla completa',
                        '2x2: Cuatro cámaras',
                        '3x3: Nueve cámaras',
                        '4x4: Dieciséis cámaras',
                        'Hasta 11x12: 128 cámaras simultáneas'
                    ],
                    'commands': [
                        'Diga "cambiar diseño" para seleccionar diferente configuración',
                        'Haga clic en cualquier cámara para ampliar',
                        'Arrastre cámaras para reorganizar el layout'
                    ]
                },
                'search': {
                    'description': 'La búsqueda inteligente permite encontrar eventos específicos rápidamente.',
                    'capabilities': [
                        'Buscar por fecha y hora específica',
                        'Buscar por tipo de evento: movimiento, cara, placa',
                        'Buscar objetos: personas, vehículos, animales',
                        'Búsqueda por descripción: "persona con camisa roja"'
                    ]
                },
                'alerts': {
                    'description': 'El sistema genera alertas automáticas basadas en eventos detectados.',
                    'types': [
                        'Movimiento detectado',
                        'Rostro reconocido',
                        'Placa detectada',
                        'Arma detectada',
                        'Comportamiento sospechoso',
                        'Pérdida de señal de cámara'
                    ],
                    'actions': [
                        'Las alertas críticas activan sirenas automáticamente',
                        'Notificaciones push a dispositivos móviles',
                        'Grabación automática de eventos'
                    ]
                },
                'lpr': {
                    'description': 'El sistema de Lectura de Placas (LPR) rastrea vehículos automáticamente.',
                    'features': [
                        'Reconocimiento de placas en tiempo real',
                        'Base de datos de placas permitidas y prohibidas',
                        'Trazabilidad completa de rutas',
                        'Alertas por placas sospechosas'
                    ]
                },
                'backup': {
                    'description': 'El sistema permite crear respaldos completos de configuración y grabaciones.',
                    'options': [
                        'Respaldo automático programado',
                        'Respaldo manual bajo demanda',
                        'Exportación de video por rango de fechas',
                        'Restauración desde archivo de respaldo'
                    ]
                }
            },
            'en': {
                'general': {
                    'description': 'CCTV Command Center Pro is an advanced AI-powered monitoring system.',
                    'features': [
                        'Video Wall with up to 128 simultaneous cameras',
                        'Real-time face recognition',
                        'Automatic license plate recognition',
                        'Weapon and suspicious behavior detection',
                        'AI-powered smart search',
                        'Vehicle route tracking',
                        'Alarm and siren control',
                        'Forensic analysis with 3D reconstruction'
                    ]
                }
            }
        }
    
    # ============== PROCESAMIENTO DE VOZ ==============
    
    async def listen_for_wake_word(self, audio_data: np.ndarray) -> bool:
        """Detectar palabra de activación en audio"""
        try:
            # Convertir audio a texto
            text = await self._speech_to_text(audio_data, language=self.current_language)
            
            if not text:
                return False
            
            text_lower = text.lower()
            
            # Verificar palabras de activación
            for wake_word in self.wake_words.get(self.current_language, []):
                if wake_word in text_lower:
                    logger.info(f"Wake word detectado: {wake_word}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error detectando wake word: {e}")
            return False
    
    async def process_voice_command(self, audio_data: np.ndarray, 
                                   language: str = None) -> AIResponse:
        """Procesar comando de voz completo"""
        
        if language is None:
            language = self.current_language
        
        try:
            # 1. Convertir voz a texto
            text = await self._speech_to_text(audio_data, language)
            
            if not text:
                return AIResponse(
                    text="No pude entender el comando. Por favor, repítelo." if language == 'es' else "I couldn't understand the command. Please repeat.",
                    language=language
                )
            
            logger.info(f"Comando de voz: {text}")
            
            # 2. Detectar idioma si no está especificado
            detected_language = self._detect_language(text)
            if detected_language != language:
                language = detected_language
            
            # 3. Extraer intención y entidades
            intent, entities = self._extract_intent(text, language)
            
            # 4. Crear objeto de comando
            command = VoiceCommand(
                text=text,
                language=language,
                confidence=0.9,
                intent=intent,
                entities=entities,
                raw_audio=audio_data
            )
            
            self.command_history.append(command)
            
            # 5. Ejecutar acción correspondiente
            response = await self._execute_command(command)
            
            # 6. Generar respuesta de voz
            await self._text_to_speech(response.text, language)
            
            return response
            
        except Exception as e:
            logger.error(f"Error procesando comando de voz: {e}")
            return AIResponse(
                text="Lo siento, ocurrió un error procesando tu comando." if language == 'es' else "Sorry, an error occurred processing your command.",
                language=language
            )
    
    async def _speech_to_text(self, audio_data: np.ndarray, 
                             language: str = 'es') -> Optional[str]:
        """Convertir audio a texto usando el mejor método disponible"""
        
        try:
            # Usar Whisper si está disponible
            if hasattr(self, 'whisper_model') and self.whisper_model:
                # Guardar audio temporalmente
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                    self._save_audio_to_wav(audio_data, tmp.name)
                    
                    lang_code = 'es' if language == 'es' else 'en'
                    result = self.whisper_model.transcribe(tmp.name, language=lang_code)
                    
                    os.unlink(tmp.name)
                    return result.get('text', '')
            
            # Fallback a speech_recognition
            if self.speech_recognizer:
                import speech_recognition as sr
                
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                    self._save_audio_to_wav(audio_data, tmp.name)
                    
                    with sr.AudioFile(tmp.name) as source:
                        audio = self.speech_recognizer.record(source)
                    
                    os.unlink(tmp.name)
                    
                    # Usar Google Speech Recognition
                    lang_map = {'es': 'es-ES', 'en': 'en-US', 'pt': 'pt-BR', 'fr': 'fr-FR'}
                    return self.speech_recognizer.recognize_google(
                        audio, 
                        language=lang_map.get(language, 'es-ES')
                    )
            
            # Fallback a Vosk
            if hasattr(self, 'vosk_model') and self.vosk_model:
                from vosk import KaldiRecognizer
                
                recognizer = KaldiRecognizer(self.vosk_model, 16000)
                
                # Convertir a bytes
                wav_bytes = self._audio_to_wav_bytes(audio_data)
                recognizer.AcceptWaveform(wav_bytes)
                
                result = json.loads(recognizer.Result())
                return result.get('text', '')
            
            return None
            
        except Exception as e:
            logger.error(f"Error en speech-to-text: {e}")
            return None
    
    async def _text_to_speech(self, text: str, language: str = 'es') -> str:
        """Convertir texto a voz"""
        
        try:
            output_path = f"/tmp/tts_{datetime.now().strftime('%Y%m%d%H%M%S')}.wav"
            
            if self.tts_engine:
                # Configurar voz según idioma
                voices = self.tts_engine.getProperty('voices')
                
                for voice in voices:
                    if language == 'es' and 'spanish' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
                    elif language == 'en' and 'english' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
                
                self.tts_engine.save_to_file(text, output_path)
                self.tts_engine.runAndWait()
                
                return output_path
            
            # Fallback a gTTS
            try:
                from gtts import gTTS
                tts = gTTS(text=text, lang=language, slow=False)
                tts.save(output_path)
                return output_path
            except ImportError:
                pass
            
            return None
            
        except Exception as e:
            logger.error(f"Error en text-to-speech: {e}")
            return None
    
    def _save_audio_to_wav(self, audio_data: np.ndarray, path: str):
        """Guardar datos de audio como archivo WAV"""
        with wave.open(path, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(16000)
            wav_file.writeframes((audio_data * 32767).astype(np.int16).tobytes())
    
    def _audio_to_wav_bytes(self, audio_data: np.ndarray) -> bytes:
        """Convertir audio a bytes WAV"""
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(16000)
            wav_file.writeframes((audio_data * 32767).astype(np.int16).tobytes())
        return buffer.getvalue()
    
    # ============== PROCESAMIENTO DE LENGUAJE NATURAL ==============
    
    def _detect_language(self, text: str) -> str:
        """Detectar idioma del texto"""
        try:
            from langdetect import detect
            detected = detect(text)
            
            lang_map = {
                'es': 'es', 'en': 'en', 'pt': 'pt', 'fr': 'fr',
                'it': 'en', 'de': 'en'  # Fallback a inglés
            }
            
            return lang_map.get(detected, 'es')
        except:
            return self.current_language
    
    def _extract_intent(self, text: str, language: str) -> tuple:
        """Extraer intención del comando usando NLP"""
        
        text_lower = text.lower()
        
        # Buscar coincidencia exacta en comandos predefinidos
        commands = self.COMMANDS.get(language, self.COMMANDS['es'])
        
        for intent, phrases in commands.items():
            for phrase in phrases:
                if phrase in text_lower:
                    entities = self._extract_entities(text, language)
                    return intent, entities
        
        # Usar NLP para clasificación si está disponible
        if self.nlp_pipeline:
            candidate_labels = list(commands.keys())
            result = self.nlp_pipeline(text, candidate_labels)
            
            if result['scores'][0] > 0.5:
                intent = result['labels'][0]
                entities = self._extract_entities(text, language)
                return intent, entities
        
        # Fallback: búsqueda por palabras clave
        entities = self._extract_entities(text, language)
        return 'unknown', entities
    
    def _extract_entities(self, text: str, language: str) -> Dict:
        """Extraer entidades del texto (números, fechas, nombres, etc.)"""
        
        entities = {
            'numbers': [],
            'dates': [],
            'times': [],
            'camera_ids': [],
            'plate_numbers': []
        }
        
        # Extraer números
        import re
        numbers = re.findall(r'\d+', text)
        entities['numbers'] = [int(n) for n in numbers]
        
        # Buscar IDs de cámara (formato: CAM001, camara 1, etc.)
        camera_patterns = [
            r'c[aá]mara\s*(\d+)',
            r'cam\s*(\d+)',
            r'channel\s*(\d+)',
            r'canal\s*(\d+)'
        ]
        for pattern in camera_patterns:
            matches = re.findall(pattern, text.lower())
            entities['camera_ids'].extend(matches)
        
        # Buscar placas (formatos comunes)
        plate_patterns = [
            r'[A-Z]{3}-?\d{3,4}',  # ABC-1234
            r'\d{3,4}-?[A-Z]{3}'   # 123-ABC
        ]
        for pattern in plate_patterns:
            matches = re.findall(pattern, text.upper())
            entities['plate_numbers'].extend(matches)
        
        return entities
    
    # ============== EJECUCIÓN DE COMANDOS ==============
    
    async def _execute_command(self, command: VoiceCommand) -> AIResponse:
        """Ejecutar el comando detectado"""
        
        intent = command.intent
        language = command.language
        entities = command.entities
        
        responses = {
            'es': {
                'show_cameras': 'Mostrando cámaras en el video wall',
                'show_alerts': 'Mostrando alertas recientes',
                'show_recordings': 'Abriendo panel de grabaciones',
                'search': 'Iniciando búsqueda inteligente',
                'show_map': 'Mostrando mapa de trazabilidad',
                'system_status': 'El sistema está funcionando correctamente',
                'control_ptz': 'Control PTZ activado',
                'create_backup': 'Iniciando respaldo del sistema',
                'help': '¿En qué puedo ayudarte? Puedes preguntarme sobre cualquier función del sistema.',
                'switch_layout': 'Cambiando diseño del video wall',
                'unknown': 'No entendí el comando. ¿Puedes repetirlo?'
            },
            'en': {
                'show_cameras': 'Showing cameras on video wall',
                'show_alerts': 'Showing recent alerts',
                'show_recordings': 'Opening recordings panel',
                'search': 'Starting smart search',
                'show_map': 'Showing route tracking map',
                'system_status': 'System is running correctly',
                'control_ptz': 'PTZ control activated',
                'create_backup': 'Starting system backup',
                'help': 'How can I help you? You can ask me about any system feature.',
                'switch_layout': 'Switching video wall layout',
                'unknown': "I didn't understand the command. Can you repeat?"
            }
        }
        
        lang_responses = responses.get(language, responses['es'])
        response_text = lang_responses.get(intent, lang_responses['unknown'])
        
        return AIResponse(
            text=response_text,
            language=language,
            action=intent,
            data=entities
        )
    
    # ============== TUTORIALES Y AYUDA ==============
    
    async def generate_tutorial(self, topic: str, language: str = 'es') -> AIResponse:
        """Generar tutorial sobre un tema específico"""
        
        kb = self.knowledge_base.get(language, self.knowledge_base['es'])
        
        if topic in kb:
            info = kb[topic]
            
            text = f"{info['description']}\n\n"
            
            if 'features' in info:
                text += "Características principales:\n"
                for feature in info['features']:
                    text += f"• {feature}\n"
            
            if 'commands' in info:
                text += "\nComandos disponibles:\n"
                for command in info['commands']:
                    text += f"• {command}\n"
            
            return AIResponse(
                text=text,
                language=language,
                action='tutorial',
                data={'topic': topic}
            )
        
        return AIResponse(
            text=f"Lo siento, no tengo información sobre '{topic}'. Prueba con: videowall, search, alerts, lpr, backup" if language == 'es' else f"Sorry, I don't have information about '{topic}'. Try: videowall, search, alerts, lpr, backup",
            language=language
        )
    
    async def answer_question(self, question: str, language: str = 'es') -> AIResponse:
        """Responder preguntas sobre el sistema"""
        
        question_lower = question.lower()
        
        # Buscar en base de conocimiento
        kb = self.knowledge_base.get(language, self.knowledge_base['es'])
        
        for topic, info in kb.items():
            if topic in question_lower:
                return await self.generate_tutorial(topic, language)
        
        # Preguntas comunes
        if any(word in question_lower for word in ['hola', 'hello', 'hi']):
            greeting = "¡Hola! Soy tu asistente de CCTV Command Center Pro. ¿En qué puedo ayudarte hoy?" if language == 'es' else "Hello! I'm your CCTV Command Center Pro assistant. How can I help you today?"
            return AIResponse(text=greeting, language=language)
        
        if any(word in question_lower for word in ['gracias', 'thanks', 'thank you']):
            thanks = "¡De nada! Estoy aquí para ayudarte cuando lo necesites." if language == 'es' else "You're welcome! I'm here to help whenever you need."
            return AIResponse(text=thanks, language=language)
        
        # Respuesta por defecto
        default_response = "Puedo ayudarte con: mostrar cámaras, buscar videos, ver alertas, controlar el sistema, o crear tutoriales. ¿Qué necesitas?" if language == 'es' else "I can help you with: showing cameras, searching videos, viewing alerts, controlling the system, or creating tutorials. What do you need?"
        
        return AIResponse(text=default_response, language=language)
    
    # ============== UTILIDADES ==============
    
    def set_language(self, language: str):
        """Cambiar idioma del agente"""
        if language in self.SUPPORTED_LANGUAGES:
            self.current_language = language
            logger.info(f"Idioma cambiado a: {self.SUPPORTED_LANGUAGES[language]}")
            return True
        return False
    
    def get_command_history(self, limit: int = 10) -> List[VoiceCommand]:
        """Obtener historial de comandos"""
        return self.command_history[-limit:]
    
    def clear_history(self):
        """Limpiar historial de comandos"""
        self.command_history = []

# Instancia global del agente
voice_agent = VoiceAIAgent()
