# 🎥 CCTV Command Center Pro

[![GitHub release](https://img.shields.io/github/v/release/tuusuario/cctv-command-center)](https://github.com/tuusuario/cctv-command-center/releases)
[![GitHub license](https://img.shields.io/github/license/tuusuario/cctv-command-center)](LICENSE)
[![Docker Pulls](https://img.shields.io/docker/pulls/tuusuario/cctv-command-center)](https://hub.docker.com/r/tuusuario/cctv-command-center)
[![Build Status](https://github.com/tuusuario/cctv-command-center/workflows/CI/badge.svg)](https://github.com/tuusuario/cctv-command-center/actions)

Sistema profesional de monitoreo CCTV con inteligencia artificial avanzada. Diseñado para instalaciones de cualquier tamaño, desde pequeñas oficinas hasta grandes centros de comando municipal.

![CCTV Command Center Pro](docs/screenshots/dashboard.png)

## ✨ Características Principales

### 🖥️ Video Wall Profesional
- Soporte para hasta **128 cámaras simultáneas**
- Layouts configurables: 1x1, 2x2, 3x3, 4x4, 6x6, 8x8, 11x12
- Streaming en tiempo real vía WebSocket
- Controles PTZ (Pan, Tilt, Zoom) integrados

### 🤖 Inteligencia Artificial
- **Reconocimiento facial** en tiempo real
- **Lectura de placas vehiculares (LPR)** con OCR
- **Detección de armas** y objetos peligrosos
- **Análisis de comportamiento** sospechoso
- **Búsqueda inteligente** con procesamiento de lenguaje natural

### 🎙️ Agente de IA con Voz
- Activación por comando de voz ("Asistente", "CCTV")
- **Multilenguaje** (Español, Inglés, Portugués, Francés)
- Predomina **español latinoamericano**
- Capacidad de crear tutoriales y guías automáticas

### 🚨 Control de Alarmas
- Control de sirenas desde el panel
- Activación automática por eventos
- Configuración de zonas y horarios
- Notificaciones push y por email

### 🗺️ Mapa de Trazabilidad
- Seguimiento de rutas de vehículos
- Visualización en mapa interactivo
- Historial de detecciones por placa

### 📱 Centros de Comando Móviles
- Interfaz responsive y PWA
- Acceso remoto seguro
- Notificaciones en tiempo real

## 🚀 Instalación Rápida

### Opción 1: Script de Instalación Automática (Ubuntu 22.04/24.04/26.04)

```bash
# Descargar e instalar automáticamente
curl -fsSL https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/scripts/install.sh | sudo bash

# O con wget
wget -qO- https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/scripts/install.sh | sudo bash
```

### Opción 2: Instalación Manual desde GitHub

```bash
# Clonar el repositorio
git clone https://github.com/tuusuario/cctv-command-center.git
cd cctv-command-center

# Ejecutar instalador
sudo bash scripts/install.sh
```

### Opción 3: Docker Compose (Recomendado)

```bash
# Descargar docker-compose.yml
curl -O https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/docker/docker-compose.yml
curl -O https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/docker/.env.example

# Configurar variables de entorno
mv .env.example .env
nano .env  # Editar configuración

# Iniciar servicios
docker-compose up -d
```

### Opción 4: Kubernetes (Production)

```bash
# Aplicar manifiestos de Kubernetes
kubectl apply -f https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/k8s/namespace.yaml
kubectl apply -f https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/k8s/
```

## 📋 Requisitos del Sistema

### Mínimos
- CPU: 4 cores
- RAM: 8 GB
- Disco: 100 GB SSD
- Red: 1 Gbps
- Sistema: Ubuntu 22.04 LTS o superior

### Recomendados
- CPU: 8+ cores (Intel i7/AMD Ryzen 7 o superior)
- RAM: 16+ GB
- Disco: 500 GB+ NVMe SSD
- GPU: NVIDIA con CUDA (para aceleración de IA)
- Red: 10 Gbps
- Sistema: Ubuntu Server 26.04 LTS

## 🔧 Configuración Post-Instalación

### 1. Acceder al Sistema
```
URL: http://localhost o http://<IP-SERVIDOR>
Usuario: admin
Contraseña: admin123
```

⚠️ **IMPORTANTE**: Cambiar la contraseña por defecto inmediatamente después del primer inicio de sesión.

### 2. Agregar Cámaras

```bash
# Usar la API REST
curl -X POST http://localhost/api/cameras \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{
    "name": "Entrada Principal",
    "device_type": "ipc",
    "protocol": "rtsp",
    "host": "192.168.1.100",
    "port": 554,
    "username": "admin",
    "password": "password"
  }'
```

### 3. Configurar Agente de Voz

```bash
# Editar configuración
sudo nano /opt/cctv-system/.env

# Configurar idioma y wake words
DEFAULT_LANGUAGE=es
WAKE_WORDS=asistente,cctv,centro de comando
```

## 📚 Documentación

- [📖 Documentación Completa](docs/README.md)
- [🔧 Guía de Configuración](docs/CONFIGURATION.md)
- [🚀 Guía de Despliegue](docs/DEPLOYMENT.md)
- [🤖 API Reference](docs/API.md)
- [❓ FAQ](docs/FAQ.md)
- [🛠️ Troubleshooting](docs/TROUBLESHOOTING.md)

## 🎮 Uso

### Comandos de Voz

El agente de IA responde a los siguientes comandos:

| Comando | Acción |
|---------|--------|
| "Asistente, mostrar cámaras" | Muestra el video wall |
| "Asistente, ver alertas" | Muestra alertas recientes |
| "Asistente, buscar persona" | Inicia búsqueda inteligente |
| "Asistente, crear tutorial" | Genera tutorial del sistema |
| "Asistente, estado del sistema" | Muestra salud del sistema |
| "Asistente, activar sirena" | Activa sirena principal |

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
GET    /api/cameras              # Listar cámaras
POST   /api/cameras              # Crear cámara
GET    /api/cameras/{id}/stream  # Obtener stream
DELETE /api/cameras/{id}         # Eliminar cámara
```

#### Alertas
```bash
GET  /api/alerts                 # Listar alertas
POST /api/alerts                 # Crear alerta
PUT  /api/alerts/{id}/acknowledge # Reconocer alerta
```

#### Búsqueda IA
```bash
POST /api/search/ai
{
    "query": "persona con camisa roja",
    "language": "es"
}
```

## 🏗️ Arquitectura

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

## 🛡️ Seguridad

- ✅ Autenticación JWT con expiración
- ✅ Control de acceso basado en roles (RBAC)
- ✅ Encriptación de contraseñas con bcrypt
- ✅ Rate limiting en API
- ✅ Firewall UFW configurado
- ✅ Fail2ban para prevención de intrusiones
- ✅ Soporte para HTTPS/SSL
- ✅ Protección CSRF
- ✅ Headers de seguridad

## 🔄 Actualización

### Actualización Automática
```bash
# Actualizar a la última versión
sudo cctv-update

# O manualmente
curl -fsSL https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/scripts/update.sh | sudo bash
```

### Actualización Manual
```bash
# Backup antes de actualizar
sudo /opt/cctv-system/scripts/backup.sh

# Descargar nueva versión
cd /opt/cctv-system
git pull origin main

# Actualizar dependencias
sudo bash scripts/update.sh
```

## 📊 Monitoreo

### Health Check
```bash
curl http://localhost/api/system/health
```

### Métricas Prometheus
```bash
curl http://localhost:8000/metrics
```

### Dashboard de Monitoreo
Acceder a `http://localhost/monitoring` para ver:
- Estado de cámaras
- Uso de recursos
- Alertas del sistema
- Estadísticas de IA

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Por favor, lee nuestra [Guía de Contribución](CONTRIBUTING.md).

1. Fork el repositorio
2. Crea tu rama de feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📜 Licencia

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 🙏 Agradecimientos

- [OpenCV](https://opencv.org/) - Procesamiento de video
- [PyTorch](https://pytorch.org/) - Framework de IA
- [FastAPI](https://fastapi.tiangolo.com/) - Framework web
- [React](https://reactjs.org/) - Biblioteca de UI
- [Whisper](https://github.com/openai/whisper) - Reconocimiento de voz

## 📞 Soporte

- 🐛 **Issues**: [GitHub Issues](https://github.com/tuusuario/cctv-command-center/issues)
- 📧 **Email**: soporte@cctv-command.center
- 💬 **Discord**: [Unirse al servidor](https://discord.gg/cctv-command)
- 📖 **Documentación**: [docs.cctv-command.center](https://docs.cctv-command.center)

## 🗺️ Roadmap

### v1.1 (Próximo)
- [ ] Soporte para cámaras 4K/8K
- [ ] Análisis de multitudes
- [ ] Integración con Alexa/Google Home
- [ ] App móvil nativa (iOS/Android)

### v2.0 (Futuro)
- [ ] Reconocimiento de emociones
- [ ] Predicción de comportamiento
- [ ] Análisis forense mejorado
- [ ] Soporte para blockchain
- [ ] Federación de servidores

---

<p align="center">
  Desarrollado con ❤️ por el equipo de CCTV Command Center Pro
  <br>
  <a href="https://github.com/tuusuario/cctv-command-center">GitHub</a> •
  <a href="https://docs.cctv-command.center">Documentación</a> •
  <a href="https://hub.docker.com/r/tuusuario/cctv-command-center">Docker Hub</a>
</p>
