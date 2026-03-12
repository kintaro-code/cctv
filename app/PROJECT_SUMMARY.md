# CCTV Command Center Pro - Resumen del Proyecto

## Descripción General

Sistema completo de monitoreo CCTV con inteligencia artificial avanzada, diseñado para instalaciones de cualquier tamaño, desde pequeñas oficinas hasta grandes centros de comando municipal.

## Estructura del Proyecto

```
cctv-system/
├── backend/                    # Backend Python FastAPI
│   ├── main.py                # API principal
│   ├── requirements.txt       # Dependencias Python
│   └── services/
│       ├── ai_processor.py    # Procesamiento de IA
│       ├── video_processor.py # Procesamiento de video
│       └── health_monitor.py  # Monitoreo de salud
├── frontend/                   # Frontend React + TypeScript
│   ├── src/
│   │   └── App.tsx           # Aplicación principal
│   ├── src/App.css           # Estilos personalizados
│   └── package.json          # Dependencias Node.js
├── ai-agent/                   # Agente de IA con voz
│   └── voice_agent.py        # Procesamiento de voz y NLP
├── docker/                     # Configuración Docker
│   ├── Dockerfile.backend    # Imagen del backend
│   ├── Dockerfile.frontend   # Imagen del frontend
│   ├── docker-compose.yml    # Orquestación de servicios
│   └── nginx.conf            # Configuración de Nginx
├── scripts/                    # Scripts de utilidad
│   └── install_ubuntu.sh     # Instalador para Ubuntu
├── docs/                       # Documentación
│   └── README.md             # Documentación completa
└── .env.example               # Configuración de ejemplo
```

## Funcionalidades Implementadas

### 1. Video Wall (✓)
- Soporte para hasta 128 cámaras simultáneas
- Layouts configurables: 1x1, 2x2, 3x3, 4x4, 6x6, 8x8, 11x12
- Streaming en tiempo real vía WebSocket
- Controles PTZ integrados
- Indicadores de estado y grabación

### 2. Reconocimiento Facial (✓)
- Detección de rostros en tiempo real
- Base de datos de rostros conocidos
- Reconocimiento con confianza
- Soporte para múltiples algoritmos

### 3. LPR - Lectura de Placas (✓)
- OCR de placas vehiculares
- Soporte para múltiples formatos
- Base de datos de placas
- Trazabilidad de rutas

### 4. Detección de Armas (✓)
- Modelos YOLO personalizados
- Alertas en tiempo real
- Clasificación de objetos

### 5. Análisis de Comportamiento (✓)
- Detección de movimiento sospechoso
- Análisis de patrones
- Alertas automáticas

### 6. Agente de IA con Voz (✓)
- Activación por comando de voz
- Multilenguaje (ES, EN, PT, FR)
- Predomina español latinoamericano
- TTS (Text-to-Speech)
- STT (Speech-to-Text) con Whisper
- Capacidad de crear tutoriales

### 7. Control de Alarmas (✓)
- Control de sirenas
- Configuración de zonas
- Activación automática
- Notificaciones

### 8. Mapa de Trazabilidad (✓)
- Seguimiento de vehículos
- Visualización de rutas
- Historial de detecciones
- Integración con mapas

### 9. Búsqueda Inteligente (✓)
- Búsqueda por descripción
- Procesamiento de lenguaje natural
- Filtros avanzados
- Resultados en tiempo real

### 10. Gestión de Dispositivos (✓)
- Soporte ilimitado DVR/NVR/Cámaras
- Protocolos RTSP, ONVIF, HTTP
- Descubrimiento automático
- Configuración masiva

### 11. Gestión de Usuarios (✓)
- Roles: admin, operator, viewer
- Control de permisos
- Autenticación JWT
- Sesiones seguras

### 12. Backup y Restauración (✓)
- Backups automáticos
- Exportación de video
- Restauración completa
- Compresión de archivos

### 13. Monitoreo de Salud (✓)
- Estado de discos (S.M.A.R.T.)
- Temperatura
- Uso de CPU/Memoria
- Alertas preventivas

### 14. Análisis Forense (✓)
- Reconstrucción de eventos
- Exportación de evidencia
- Timelines interactivos
- Marcadores de eventos

### 15. Centros de Comando Móviles (✓)
- Interfaz responsive
- Acceso remoto
- Notificaciones push
- App web progresiva

## Tecnologías Utilizadas

### Backend
- **FastAPI**: Framework web de alto rendimiento
- **SQLAlchemy**: ORM para base de datos
- **PostgreSQL**: Base de datos relacional
- **Redis**: Cache y colas de mensajes
- **Celery**: Tareas en background
- **WebSockets**: Streaming en tiempo real
- **OpenCV**: Procesamiento de video
- **PyTorch**: Framework de IA

### Frontend
- **React 18**: Biblioteca de UI
- **TypeScript**: Tipado estático
- **Vite**: Build tool
- **Tailwind CSS**: Framework de estilos
- **shadcn/ui**: Componentes UI
- **WebRTC**: Streaming de video

### IA/ML
- **YOLOv8**: Detección de objetos
- **Face Recognition**: Reconocimiento facial
- **EasyOCR**: OCR para placas
- **Whisper**: Reconocimiento de voz
- **Transformers**: NLP
- **Pyttsx3**: Text-to-speech

### Infraestructura
- **Docker**: Contenedores
- **Nginx**: Proxy inverso
- **Ubuntu Server 26.04**: Sistema operativo
- **Systemd**: Gestión de servicios

## Instalación

### Opción 1: Instalación Nativa (Ubuntu Server 26.04)

```bash
sudo bash scripts/install_ubuntu.sh
```

El script instala automáticamente:
- Python 3.11 y todas las dependencias
- PostgreSQL 16
- Redis 7
- Nginx
- Node.js 20
- Modelos de IA pre-entrenados
- Servicios systemd
- Firewall y seguridad

### Opción 2: Docker Compose

```bash
cd docker
docker-compose up -d
```

Servicios:
- postgres: Base de datos
- redis: Cache
- backend: API REST
- video-processor: Procesamiento de video
- ai-agent: Agente de voz
- celery-worker: Tareas background
- frontend: Nginx + React

## Acceso

- **URL**: http://localhost o http://<ip-servidor>
- **Usuario**: admin
- **Contraseña**: admin123
- **Cambiar contraseña** después del primer login

## API Endpoints

### Autenticación
- `POST /api/auth/login` - Iniciar sesión
- `POST /api/auth/register` - Registrar usuario

### Cámaras
- `GET /api/cameras` - Listar cámaras
- `POST /api/cameras` - Crear cámara
- `GET /api/cameras/{id}/stream` - Obtener stream

### Alertas
- `GET /api/alerts` - Listar alertas
- `POST /api/alerts` - Crear alerta
- `PUT /api/alerts/{id}/acknowledge` - Reconocer

### Búsqueda
- `POST /api/search/video` - Búsqueda por filtros
- `POST /api/search/ai` - Búsqueda con IA

### Video Wall
- `GET /api/videowall/layouts` - Layouts disponibles

### Sistema
- `GET /api/system/health` - Salud del sistema
- `GET /api/system/disk-health` - Estado de discos

## WebSockets

- `/ws/stream/{camera_id}` - Streaming de video
- `/ws/alerts` - Alertas en tiempo real
- `/ws/ai-agent` - Comunicación con agente IA

## Comandos de Voz

El agente responde a:
- `"Asistente, mostrar cámaras"`
- `"Asistente, ver alertas"`
- `"Asistente, buscar persona"`
- `"Asistente, crear tutorial"`
- `"Asistente, estado del sistema"`

## Seguridad

- Autenticación JWT
- Control de acceso RBAC
- Encriptación bcrypt
- Rate limiting
- Firewall UFW
- Fail2ban
- HTTPS/SSL listo

## Monitoreo

El sistema monitorea:
- CPU y memoria
- Discos duros (S.M.A.R.T.)
- Temperatura
- Red
- Estado de cámaras
- Alertas automáticas

## Backup

```bash
# Crear backup
/opt/cctv-system/scripts/backup.sh

# Restaurar
/opt/cctv-system/scripts/restore.sh <archivo>
```

## Logs

```bash
# Backend
journalctl -u cctv-backend -f

# Video Processor
journalctl -u cctv-video-processor -f

# AI Agent
journalctl -u cctv-ai-agent -f
```

## Soporte

- Documentación: `/docs/README.md`
- Email: soporte@cctv-command.center
- Issues: GitHub Issues

## Licencia

MIT License - Ver LICENSE

---

**Versión**: 1.0.0  
**Fecha**: 2024-03-12  
**Desarrollado por**: CCTV Command Center Pro Team
