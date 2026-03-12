# 🚀 Guía de Instalación

Esta guía te ayudará a instalar CCTV Command Center Pro en tu sistema.

## 📋 Requisitos del Sistema

### Mínimos
- **CPU**: 4 cores (Intel i3/AMD Ryzen 3 o superior)
- **RAM**: 8 GB
- **Disco**: 100 GB SSD
- **Red**: 1 Gbps
- **Sistema**: Ubuntu 22.04 LTS o superior

### Recomendados
- **CPU**: 8+ cores (Intel i7/AMD Ryzen 7 o superior)
- **RAM**: 16+ GB
- **Disco**: 500 GB+ NVMe SSD
- **GPU**: NVIDIA con CUDA (para aceleración de IA)
- **Red**: 10 Gbps
- **Sistema**: Ubuntu Server 26.04 LTS

## 🛠️ Métodos de Instalación

### Opción 1: Script Automático (Recomendado)

El método más fácil y rápido de instalar:

```bash
# Descargar e instalar
curl -fsSL https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/scripts/install.sh | sudo bash
```

El script automáticamente:
1. Detecta tu sistema operativo
2. Instala todas las dependencias
3. Configura Docker y Docker Compose
4. Descarga las imágenes más recientes
5. Inicia todos los servicios

### Opción 2: Docker Compose

Para usuarios que prefieren más control:

```bash
# Crear directorio de trabajo
mkdir -p cctv-system && cd cctv-system

# Descargar archivos de configuración
curl -O https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/docker/docker-compose.yml
curl -O https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/docker/.env.example

# Configurar variables de entorno
mv .env.example .env
nano .env  # Editar configuración

# Iniciar servicios
docker-compose up -d
```

### Opción 3: Instalación Manual (Nativa)

Para usuarios avanzados que quieren control total:

#### 1. Instalar Dependencias

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar dependencias
sudo apt install -y \
    curl wget git build-essential \
    python3 python3-pip python3-venv \
    postgresql postgresql-contrib \
    redis-server nginx \
    ffmpeg libsm6 libxext6 libgl1-mesa-glx
```

#### 2. Configurar PostgreSQL

```bash
# Crear usuario y base de datos
sudo -u postgres psql << EOF
CREATE USER cctv_user WITH PASSWORD 'tu_password_seguro';
CREATE DATABASE cctv_db OWNER cctv_user;
GRANT ALL PRIVILEGES ON DATABASE cctv_db TO cctv_user;
\q
EOF
```

#### 3. Descargar e Instalar

```bash
# Crear directorio
sudo mkdir -p /opt/cctv-system
sudo chown $USER:$USER /opt/cctv-system
cd /opt/cctv-system

# Descargar código
git clone https://github.com/tuusuario/cctv-command-center.git .

# Instalar dependencias Python
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt

# Configurar variables de entorno
cp .env.example .env
nano .env

# Iniciar servicios
sudo bash scripts/install.sh
```

### Opción 4: Kubernetes (Production)

Para despliegues a gran escala:

```bash
# Aplicar manifiestos
kubectl apply -f https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/k8s/namespace.yaml
kubectl apply -f https://raw.githubusercontent.com/tuusuario/cctv-command-center/main/k8s/

# Verificar despliegue
kubectl get pods -n cctv-system
```

## ⚙️ Configuración Post-Instalación

### 1. Acceder al Sistema

```
URL: http://localhost o http://<IP-DEL-SERVIDOR>
Usuario: admin
Contraseña: admin123
```

⚠️ **IMPORTANTE**: Cambia la contraseña por defecto inmediatamente.

### 2. Configurar Cámaras

#### Vía Web
1. Ir a "Dispositivos" > "Agregar Cámara"
2. Completar información de conexión
3. Guardar y verificar conexión

#### Vía API

```bash
# Obtener token
curl -X POST http://localhost/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# Agregar cámara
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

Editar archivo `.env`:

```env
DEFAULT_LANGUAGE=es
VOICE_ENABLED=true
WAKE_WORDS=asistente,cctv,centro de comando
```

### 4. Configurar SSL/TLS (Opcional pero Recomendado)

#### Con Let's Encrypt

```bash
# Instalar certbot
sudo apt install certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d tu-dominio.com
```

#### Con Certificado Propio

```bash
# Copiar certificados
sudo cp tu-certificado.crt /opt/cctv-system/ssl/cert.pem
sudo cp tu-llave.key /opt/cctv-system/ssl/key.pem

# Reiniciar nginx
sudo systemctl restart nginx
```

## 🔧 Solución de Problemas de Instalación

### Error: "Puerto 80 en uso"

```bash
# Verificar qué proceso usa el puerto
sudo lsof -i :80

# Detener el proceso o cambiar el puerto de CCTV
# Editar docker-compose.yml y cambiar el mapeo de puertos
```

### Error: "No se puede conectar a PostgreSQL"

```bash
# Verificar estado de PostgreSQL
sudo systemctl status postgresql

# Verificar configuración de pg_hba.conf
sudo nano /etc/postgresql/16/main/pg_hba.conf

# Reiniciar PostgreSQL
sudo systemctl restart postgresql
```

### Error: "Permiso denegado en /var/lib/cctv-system"

```bash
# Corregir permisos
sudo chown -R cctv:cctv /var/lib/cctv-system
sudo chmod 755 /var/lib/cctv-system
```

## 📊 Verificar Instalación

```bash
# Verificar servicios Docker
docker-compose ps

# Ver logs
docker-compose logs -f backend

# Verificar API
curl http://localhost/api/system/health

# Verificar WebSocket
wscat -c ws://localhost/ws/alerts
```

## 🔄 Actualización

```bash
# Usando el script de actualización
sudo bash /opt/cctv-system/scripts/update.sh

# O manualmente
cd /opt/cctv-system
docker-compose pull
docker-compose up -d
```

## 🗑️ Desinstalación

```bash
# Detener y eliminar contenedores
cd /opt/cctv-system
docker-compose down -v

# Eliminar imágenes
docker rmi $(docker images | grep cctv | awk '{print $3}')

# Eliminar datos (¡CUIDADO!)
sudo rm -rf /var/lib/cctv-system
sudo rm -rf /opt/cctv-system
```

## 📞 Soporte

Si tienes problemas con la instalación:

1. Revisa los [logs](LOGS.md)
2. Consulta la [FAQ](FAQ.md)
3. Abre un [issue en GitHub](https://github.com/tuusuario/cctv-command-center/issues)
4. Únete a nuestro [Discord](https://discord.gg/cctv-command)

---

**Siguiente**: [Configuración](CONFIGURATION.md)
