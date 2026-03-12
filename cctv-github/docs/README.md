# 📚 Documentación de CCTV Command Center Pro

Bienvenido a la documentación oficial de CCTV Command Center Pro.

## 📖 Índice

### 🚀 Primeros Pasos
- [Instalación](INSTALLATION.md) - Guías de instalación paso a paso
- [Configuración](CONFIGURATION.md) - Configuración del sistema
- [Actualización](UPDATE.md) - Cómo actualizar el sistema

### 💻 Uso
- [Interfaz Web](WEB_INTERFACE.md) - Guía de la interfaz de usuario
- [Comandos de Voz](VOICE_COMMANDS.md) - Lista de comandos del agente IA
- [API REST](API.md) - Documentación de la API
- [WebSockets](WEBSOCKETS.md) - Streaming en tiempo real

### 🔧 Configuración Avanzada
- [Cámaras](CAMERAS.md) - Configuración de cámaras
- [IA y Machine Learning](AI_ML.md) - Configuración de inteligencia artificial
- [Alarmas](ALARMS.md) - Configuración de alarmas y sirenas
- [Backup y Restauración](BACKUP.md) - Gestión de backups

### 🛡️ Seguridad
- [Autenticación](AUTHENTICATION.md) - Sistema de autenticación
- [Roles y Permisos](ROLES.md) - Control de acceso
- [SSL/TLS](SSL.md) - Configuración de certificados SSL

### 🔍 Solución de Problemas
- [FAQ](FAQ.md) - Preguntas frecuentes
- [Troubleshooting](TROUBLESHOOTING.md) - Guía de solución de problemas
- [Logs](LOGS.md) - Interpretación de logs

### 🏗️ Desarrollo
- [Arquitectura](ARCHITECTURE.md) - Arquitectura del sistema
- [Contribuir](../CONTRIBUTING.md) - Guía para contribuyentes
- [Changelog](../CHANGELOG.md) - Historial de cambios

## 🎯 Guías Rápidas

### Instalación Rápida

```bash
# Ubuntu/Debian
curl -fsSL https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/scripts/install.sh | sudo bash

# Docker
curl -O https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/docker/docker-compose.yml
docker-compose up -d
```

### Agregar una Cámara

```bash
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

### Comandos de Voz

| Comando | Acción |
|---------|--------|
| "Asistente, mostrar cámaras" | Abre el video wall |
| "Asistente, ver alertas" | Muestra alertas recientes |
| "Asistente, buscar persona" | Inicia búsqueda inteligente |

## 📞 Soporte

- 🐛 **Issues**: [GitHub Issues](https://github.com/tuusuario/cctv-command-center/issues)
- 💬 **Discord**: [Servidor oficial](https://discord.gg/cctv-command)
- 📧 **Email**: soporte@cctv-command.center

## 📄 Licencia

Este proyecto está licenciado bajo la [Licencia MIT](../LICENSE).

---

Última actualización: 2024-03-12
