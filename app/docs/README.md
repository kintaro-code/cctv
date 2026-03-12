# CCTV Command Center Pro

Sistema completo de monitoreo CCTV con inteligencia artificial, reconocimiento facial, lectura de placas vehiculares, detección de armas y comportamiento sospechoso.

## Características Principales

### Video Wall
- Soporte para hasta **128 cámaras simultáneas**
- Múltiples layouts configurables (1x1, 2x2, 3x3, 4x4, 6x6, 8x8, 11x12)
- Streaming en tiempo real vía WebSocket
- Controles PTZ (Pan, Tilt, Zoom) integrados
- Visualización de estado de grabación

### Inteligencia Artificial
- **Reconocimiento facial** en tiempo real
- **Lectura de placas vehiculares (LPR)** con OCR
- **Detección de armas** y objetos peligrosos
- **Análisis de comportamiento** sospechoso
- **Búsqueda inteligente** de video con procesamiento de lenguaje natural

### Agente de IA con Voz
- Activación por comando de voz ("Asistente", "CCTV")
- **Multilenguaje** (Español, Inglés, Portugués, Francés)
- Predomina **español latinoamericano**
- Respuesta hablada con TTS
- Capacidad de crear tutoriales y guías

### Control de Alarmas
- Control de sirenas desde el panel
- Activación automática por eventos
- Configuración de zonas y horarios
- Notificaciones push y por email

### Mapa de Trazabilidad
- Seguimiento de rutas de vehículos
- Visualización en mapa interactivo
- Historial de detecciones por placa
- Integración con Google Maps / OpenStreetMap

### Gestión de Dispositivos
- Soporte ilimitado de **DVR, NVR y cámaras IP**
- Protocolos: RTSP, ONVIF, HTTP
- Descubrimiento automático de dispositivos
- Configuración masiva

### Salud del Sistema
- Monitoreo de discos duros (S.M.A.R.T.)
- Temperatura y estado de salud
- Uso de CPU, memoria y red
- Alertas preventivas

### Backup y Restauración
- Backups automáticos programados
- Exportación de video por demanda
- Restauración completa del sistema
- Archivos de configuración

## Requisitos del Sistema

### Mínimos
- CPU: 4 cores
- RAM: 8 GB
- Disco: 100 GB SSD
- Red: 1 Gbps

### Recomendados
- CPU: 8+ cores
- RAM: 16+ GB
- Disco: 500 GB+ NVMe SSD
- GPU: NVIDIA con CUDA (para aceleración de IA)
- Red: 10 Gbps

## Instalación

### Método 1: Instalación Nativa en Ubuntu Server 26.04

```bash
# Descargar el script de instalación
wget https://github.com/cctv-system/cctv-command-center/releases/download/v1.0/install_ubuntu.sh

# Hacer ejecutable
chmod +x install_ubuntu.sh

# Ejecutar como root
sudo ./install_ubuntu.sh
```

El script instalará automáticamente:
- Python 3.11 y dependencias
- PostgreSQL 16
- Redis 7
- Nginx
- Node.js 20
- Modelos de IA
- Servicios systemd

### Método 2: Instalación con Docker

```bash
# Clonar el repositorio
git clone https://github.com/cctv-system/cctv-command-center.git
cd cctv-command-center

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus configuraciones

# Iniciar servicios
docker-compose up -d
```

Servicios incluidos:
- `postgres`: Base de datos
- `redis`: Cache y colas
- `backend`: API REST y WebSockets
- `video-processor`: Procesamiento de video
- `ai-agent`: Agente de IA con voz
- `celery-worker`: Tareas en background
- `frontend`: Interfaz web Nginx
- `health-monitor`: Monitoreo del sistema

## Configuración

### Variables de Entorno

```env
# Base de datos
DATABASE_URL=postgresql://cctv_user:password@localhost:5432/cctv_db

# Seguridad
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0

# Directorios
DATA_DIR=/var/lib/cctv-system
LOG_DIR=/var/log/cctv-system
MODELS_DIR=/opt/cctv-system/models

# Configuración de IA
AI_ENABLED=true
FACE_RECOGNITION_ENABLED=true
LPR_ENABLED=true
WEAPON_DETECTION_ENABLED=true
BEHAVIOR_ANALYSIS_ENABLED=true

# Voz
VOICE_ENABLED=true
DEFAULT_LANGUAGE=es
```

### Agregar Cámaras

```python
# Ejemplo de configuración de cámara
{
    "name": "Entrada Principal",
    "device_type": "ipc",
    "protocol": "rtsp",
    "host": "192.168.1.100",
    "port": 554,
    "username": "admin",
    "password": "password",
    "stream_url": "rtsp://admin:password@192.168.1.100:554/stream1",
    "ai_enabled": true,
    "ai_features": ["face_recognition", "lpr"]
}
```

## Uso

### Acceso Web
- URL: `http://localhost` o `http://<ip-servidor>`
- Usuario por defecto: `admin`
- Contraseña por defecto: `admin123`

**IMPORTANTE**: Cambiar la contraseña por defecto después del primer inicio de sesión.

### Comandos de Voz

El agente de IA responde a los siguientes comandos:

- `"Asistente, mostrar cámaras"` - Muestra el video wall
- `"Asistente, ver alertas"` - Muestra alertas recientes
- `"Asistente, buscar persona"` - Inicia búsqueda inteligente
- `"Asistente, crear tutorial"` - Genera tutorial del sistema
- `"Asistente, estado del sistema"` - Muestra salud del sistema

### API REST

#### Autenticación
```bash
POST /api/auth/login
{
    "username": "admin",
    "password": "admin123"
}
```

#### Cámaras
```bash
GET /api/cameras              # Listar cámaras
POST /api/cameras             # Crear cámara
GET /api/cameras/{id}/stream  # Obtener URL de stream
```

#### Alertas
```bash
GET /api/alerts               # Listar alertas
POST /api/alerts              # Crear alerta
PUT /api/alerts/{id}/acknowledge  # Reconocer alerta
```

#### Búsqueda IA
```bash
POST /api/search/ai
{
    "query": "persona con camisa roja",
    "language": "es"
}
```

## Comandos Útiles

### Gestión de Servicios
```bash
# Iniciar servicios
sudo systemctl start cctv-backend cctv-video-processor cctv-ai-agent

# Detener servicios
sudo systemctl stop cctv-backend cctv-video-processor cctv-ai-agent

# Ver estado
sudo systemctl status cctv-backend

# Ver logs
sudo journalctl -u cctv-backend -f
```

### Backup y Restauración
```bash
# Crear backup
sudo /opt/cctv-system/scripts/backup.sh

# Restaurar backup
sudo /opt/cctv-system/scripts/restore.sh /var/backups/cctv-system/cctv_backup_20240312_120000.tar.gz
```

### Docker
```bash
# Iniciar servicios
docker-compose up -d

# Ver logs
docker-compose logs -f backend

# Reiniciar servicio
docker-compose restart backend

# Actualizar
docker-compose pull
docker-compose up -d
```

## Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENTE WEB                          │
│                     (React + TypeScript)                    │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTPS/WebSocket
┌──────────────────────▼──────────────────────────────────────┐
│                         NGINX                               │
│              (Proxy Inverso + Static Files)                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐ ┌────▼─────┐ ┌──────▼──────┐
│   BACKEND    │ │  VIDEO   │ │   AGENTE    │
│    (FastAPI) │ │PROCESSOR │ │     IA      │
└───────┬──────┘ └────┬─────┘ └──────┬──────┘
        │             │              │
        └─────────────┼──────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
┌───────▼─────┐ ┌────▼────┐ ┌──────▼──────┐
│  POSTGRES   │ │  REDIS  │ │   MODELOS   │
│   (Datos)   │ │ (Cache) │ │    (IA)     │
└─────────────┘ └─────────┘ └─────────────┘
```

## Seguridad

- Autenticación JWT con expiración
- Control de acceso basado en roles (RBAC)
- Encriptación de contraseñas con bcrypt
- Protección contra inyección SQL
- Rate limiting en API
- Firewall UFW configurado
- Fail2ban para prevención de intrusiones
- Soporte para HTTPS/SSL

## Troubleshooting

### Problemas de Conexión a Cámaras
```bash
# Verificar conectividad
ping <ip-camara>

# Probar stream RTSP
ffplay rtsp://usuario:password@ip:554/stream1

# Ver logs
sudo journalctl -u cctv-video-processor -f
```

### Problemas de Rendimiento
```bash
# Monitorear recursos
htop
iotop

# Ver uso de GPU (si disponible)
nvidia-smi

# Optimizar procesamiento
# Editar /opt/cctv-system/.env y ajustar:
# AI_MAX_WORKERS=2
# VIDEO_QUALITY=medium
```

### Restaurar Base de Datos
```bash
# Backup manual
sudo -u postgres pg_dump cctv_db > backup.sql

# Restaurar
sudo -u postgres psql cctv_db < backup.sql
```

## Contribuir

1. Fork el repositorio
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## Licencia

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## Soporte

- Documentación: https://docs.cctv-command.center
- Issues: https://github.com/cctv-system/cctv-command-center/issues
- Email: soporte@cctv-command.center

## Roadmap

### v1.1 (Próximo)
- [ ] Soporte para cámaras 4K
- [ ] Análisis de multitudes
- [ ] Integración con Alexa/Google Home
- [ ] App móvil nativa

### v2.0 (Futuro)
- [ ] Reconocimiento de emociones
- [ ] Predicción de comportamiento
- [ ] Análisis forense mejorado
- [ ] Soporte para blockchain

---

Desarrollado con ❤️ por el equipo de CCTV Command Center Pro
