#!/bin/bash
# CCTV Command Center Pro - Script de Instalación para Ubuntu Server 26.04
# Este script instala y configura el sistema completo de monitoreo CCTV

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Variables de configuración
INSTALL_DIR="/opt/cctv-system"
DATA_DIR="/var/lib/cctv-system"
LOG_DIR="/var/log/cctv-system"
BACKUP_DIR="/var/backups/cctv-system"
SERVICE_USER="cctv"
SERVICE_GROUP="cctv"
POSTGRES_DB="cctv_db"
POSTGRES_USER="cctv_user"
POSTGRES_PASS=$(openssl rand -base64 32)
JWT_SECRET=$(openssl rand -base64 64)

# Funciones de utilidad
print_status() {
    echo -e "${BLUE}[*]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Verificar si se ejecuta como root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "Este script debe ejecutarse como root"
        exit 1
    fi
}

# Verificar versión de Ubuntu
check_ubuntu_version() {
    if ! grep -q "Ubuntu" /etc/os-release; then
        print_error "Este script está diseñado para Ubuntu Server"
        exit 1
    fi
    
    VERSION=$(lsb_release -rs)
    print_status "Versión de Ubuntu detectada: $VERSION"
}

# Actualizar sistema
update_system() {
    print_status "Actualizando el sistema..."
    apt-get update
    apt-get upgrade -y
    print_success "Sistema actualizado"
}

# Instalar dependencias del sistema
install_system_deps() {
    print_status "Instalando dependencias del sistema..."
    
    apt-get install -y \
        curl \
        wget \
        git \
        build-essential \
        cmake \
        pkg-config \
        libssl-dev \
        libffi-dev \
        python3-dev \
        python3-pip \
        python3-venv \
        nodejs \
        npm \
        nginx \
        postgresql \
        postgresql-contrib \
        redis-server \
        ffmpeg \
        libsm6 \
        libxext6 \
        libxrender-dev \
        libgomp1 \
        libglib2.0-0 \
        libgl1-mesa-glx \
        v4l-utils \
        uvicorn \
        htop \
        iotop \
        nethogs \
        smartmontools \
        nvme-cli \
        fail2ban \
        ufw \
        certbot \
        python3-certbot-nginx
    
    print_success "Dependencias del sistema instaladas"
}

# Instalar Docker
install_docker() {
    print_status "Instalando Docker..."
    
    if ! command -v docker &> /dev/null; then
        curl -fsSL https://get.docker.com -o get-docker.sh
        sh get-docker.sh
        usermod -aG docker $SERVICE_USER
        systemctl enable docker
        systemctl start docker
        print_success "Docker instalado"
    else
        print_warning "Docker ya está instalado"
    fi
    
    # Instalar Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        chmod +x /usr/local/bin/docker-compose
        print_success "Docker Compose instalado"
    fi
}

# Crear usuario y grupos del servicio
create_service_user() {
    print_status "Creando usuario de servicio..."
    
    if ! id "$SERVICE_USER" &>/dev/null; then
        useradd -r -s /bin/false -d $INSTALL_DIR -m -U $SERVICE_USER
        print_success "Usuario $SERVICE_USER creado"
    else
        print_warning "Usuario $SERVICE_USER ya existe"
    fi
    
    # Agregar usuario a grupos necesarios
    usermod -aG video $SERVICE_USER
    usermod -aG audio $SERVICE_USER
}

# Configurar PostgreSQL
setup_postgresql() {
    print_status "Configurando PostgreSQL..."
    
    systemctl enable postgresql
    systemctl start postgresql
    
    # Crear usuario y base de datos
    sudo -u postgres psql << EOF
CREATE USER $POSTGRES_USER WITH PASSWORD '$POSTGRES_PASS';
CREATE DATABASE $POSTGRES_DB OWNER $POSTGRES_USER;
GRANT ALL PRIVILEGES ON DATABASE $POSTGRES_DB TO $POSTGRES_USER;
\q
EOF
    
    # Configurar acceso local
    cat > /etc/postgresql/16/main/pg_hba.conf << EOF
# CCTV System PostgreSQL Configuration
local   all             postgres                                peer
local   $POSTGRES_DB    $POSTGRES_USER                          md5
host    $POSTGRES_DB    $POSTGRES_USER    127.0.0.1/32          md5
host    $POSTGRES_DB    $POSTGRES_USER    ::1/128               md5
EOF
    
    systemctl restart postgresql
    print_success "PostgreSQL configurado"
}

# Configurar Redis
setup_redis() {
    print_status "Configurando Redis..."
    
    systemctl enable redis-server
    systemctl start redis-server
    
    # Configurar Redis para persistencia
    cat >> /etc/redis/redis.conf << EOF

# CCTV System Redis Configuration
maxmemory 512mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
EOF
    
    systemctl restart redis-server
    print_success "Redis configurado"
}

# Crear estructura de directorios
create_directories() {
    print_status "Creando estructura de directorios..."
    
    mkdir -p $INSTALL_DIR/{backend,frontend,ai-agent,models,ssl,config}
    mkdir -p $DATA_DIR/{recordings,thumbnails,exports,faces,plates}
    mkdir -p $LOG_DIR
    mkdir -p $BACKUP_DIR
    
    chown -R $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR
    chown -R $SERVICE_USER:$SERVICE_GROUP $DATA_DIR
    chown -R $SERVICE_USER:$SERVICE_GROUP $LOG_DIR
    chown -R $SERVICE_USER:$SERVICE_GROUP $BACKUP_DIR
    
    chmod 755 $INSTALL_DIR
    chmod 750 $DATA_DIR
    chmod 755 $LOG_DIR
    chmod 750 $BACKUP_DIR
    
    print_success "Directorios creados"
}

# Instalar dependencias de Python
install_python_deps() {
    print_status "Instalando dependencias de Python..."
    
    cd $INSTALL_DIR
    
    # Crear entorno virtual
    python3 -m venv venv
    source venv/bin/activate
    
    # Actualizar pip
    pip install --upgrade pip setuptools wheel
    
    # Instalar dependencias principales
    pip install \
        fastapi==0.109.0 \
        uvicorn[standard]==0.27.0 \
        sqlalchemy==2.0.25 \
        psycopg2-binary==2.9.9 \
        python-jose[cryptography]==3.3.0 \
        passlib[bcrypt]==1.7.4 \
        python-multipart==0.0.6 \
        pydantic==2.5.3 \
        pydantic-settings==2.1.0 \
        websockets==12.0 \
        redis==5.0.1 \
        celery==5.3.6 \
        numpy==1.26.3 \
        opencv-python==4.9.0.80 \
        opencv-contrib-python==4.9.0.80 \
        pillow==10.2.0 \
        ffmpeg-python==0.2.0 \
        aiofiles==23.2.1 \
        aiohttp==3.9.1 \
        python-socketio==5.11.0 \
        schedule==1.2.1 \
        psutil==5.9.8 \
        requests==2.31.0 \
        httpx==0.26.0 \
        email-validator==2.1.0 \
        python-dateutil==2.8.2 \
        pytz==2023.3
    
    # Instalar dependencias de IA
    pip install \
        torch==2.1.2 \
        torchvision==0.16.2 \
        torchaudio==2.1.2 \
        --index-url https://download.pytorch.org/whl/cpu
    
    pip install \
        transformers==4.36.2 \
        sentence-transformers==2.2.2 \
        easyocr==1.7.1 \
        ultralytics==8.1.2 \
        deepface==0.0.81 \
        facenet-pytorch==2.5.3 \
        scikit-learn==1.4.0 \
        scipy==1.12.0
    
    # Instalar dependencias de voz
    pip install \
        SpeechRecognition==3.10.1 \
        pyttsx3==2.90 \
        gTTS==2.5.0 \
        pydub==0.25.1 \
        webrtcvad==2.0.10 \
        openai-whisper==20231117
    
    # Instalar utilidades adicionales
    pip install \
        langdetect==1.0.9 \
        googletrans==4.0.0rc1 \
        geopy==2.4.1 \
        folium==0.15.1
    
    chown -R $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR/venv
    
    print_success "Dependencias de Python instaladas"
}

# Descargar modelos de IA
download_ai_models() {
    print_status "Descargando modelos de IA..."
    
    MODELS_DIR="$INSTALL_DIR/models"
    cd $MODELS_DIR
    
    # Crear script de descarga de modelos
    cat > download_models.py << 'PYTHON_EOF'
import os
import urllib.request
import zipfile
import shutil

models_dir = "/opt/cctv-system/models"
os.makedirs(models_dir, exist_ok=True)

# Modelos a descargar
models = {
    # Face detection
    "deploy.prototxt": "https://raw.githubusercontent.com/opencv/opencv/master/samples/dnn/face_detector/deploy.prototxt",
    "res10_300x300_ssd_iter_140000.caffemodel": "https://github.com/opencv/opencv_3rdparty/raw/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel",
    
    # YOLOv4 para detección de objetos
    "yolov4.cfg": "https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov4.cfg",
    "yolov4.weights": "https://github.com/AlexeyAB/darknet/releases/download/darknet_yolo_v3_optimal/yolov4.weights",
    "coco.names": "https://raw.githubusercontent.com/AlexeyAB/darknet/master/data/coco.names",
}

print("Descargando modelos...")
for filename, url in models.items():
    filepath = os.path.join(models_dir, filename)
    if not os.path.exists(filepath):
        print(f"Descargando {filename}...")
        try:
            urllib.request.urlretrieve(url, filepath)
            print(f"✓ {filename} descargado")
        except Exception as e:
            print(f"✗ Error descargando {filename}: {e}")
    else:
        print(f"✓ {filename} ya existe")

print("\nDescarga de modelos completada!")
PYTHON_EOF
    
    python3 download_models.py
    chown -R $SERVICE_USER:$SERVICE_GROUP $MODELS_DIR
    
    print_success "Modelos de IA descargados"
}

# Configurar Nginx
setup_nginx() {
    print_status "Configurando Nginx..."
    
    # Crear configuración del sitio
    cat > /etc/nginx/sites-available/cctv-system << 'NGINX_EOF'
upstream backend {
    server 127.0.0.1:8000;
}

upstream websocket {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name _;
    
    client_max_body_size 100M;
    
    # Frontend
    location / {
        root /opt/cctv-system/frontend/dist;
        try_files $uri $uri/ /index.html;
        
        # Cache estáticos
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # API Backend
    location /api/ {
        proxy_pass http://backend/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }
    
    # WebSockets
    location /ws/ {
        proxy_pass http://websocket;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 86400;
    }
    
    # Archivos de medios
    location /media/ {
        alias /var/lib/cctv-system/;
        autoindex off;
        
        # Protección de archivos
        location ~* \.(mp4|avi|mkv)$ {
            valid_referers server_names ~\.cctv-system\.local$;
            if ($invalid_referer) {
                return 403;
            }
        }
    }
    
    # Logs
    access_log /var/log/nginx/cctv-access.log;
    error_log /var/log/nginx/cctv-error.log;
}
NGINX_EOF
    
    # Habilitar sitio
    ln -sf /etc/nginx/sites-available/cctv-system /etc/nginx/sites-enabled/
    rm -f /etc/nginx/sites-enabled/default
    
    # Verificar configuración
    nginx -t
    
    systemctl enable nginx
    systemctl restart nginx
    
    print_success "Nginx configurado"
}

# Crear servicios systemd
create_systemd_services() {
    print_status "Creando servicios systemd..."
    
    # Servicio principal del backend
    cat > /etc/systemd/system/cctv-backend.service << EOF
[Unit]
Description=CCTV Command Center Pro - Backend
After=network.target postgresql.service redis.service
Wants=postgresql.service redis.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_GROUP
WorkingDirectory=$INSTALL_DIR/backend
Environment=PATH=$INSTALL_DIR/venv/bin
Environment=DATABASE_URL=postgresql://$POSTGRES_USER:$POSTGRES_PASS@localhost/$POSTGRES_DB
Environment=SECRET_KEY=$JWT_SECRET
Environment=REDIS_URL=redis://localhost:6379/0
Environment=DATA_DIR=$DATA_DIR
Environment=LOG_DIR=$LOG_DIR
Environment=MODELS_DIR=$INSTALL_DIR/models
Environment=PYTHONUNBUFFERED=1

ExecStart=$INSTALL_DIR/venv/bin/uvicorn main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4 \
    --loop uvloop \
    --http h11 \
    --ws websockets

ExecReload=/bin/kill -HUP \$MAINPID
KillMode=mixed
Restart=always
RestartSec=5

# Límites de recursos
LimitNOFILE=65536
LimitNPROC=4096

# Seguridad
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$DATA_DIR $LOG_DIR

[Install]
WantedBy=multi-user.target
EOF

    # Servicio de procesamiento de video
    cat > /etc/systemd/system/cctv-video-processor.service << EOF
[Unit]
Description=CCTV Command Center Pro - Video Processor
After=cctv-backend.service
Wants=cctv-backend.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_GROUP
WorkingDirectory=$INSTALL_DIR/backend
Environment=PATH=$INSTALL_DIR/venv/bin
Environment=DATABASE_URL=postgresql://$POSTGRES_USER:$POSTGRES_PASS@localhost/$POSTGRES_DB
Environment=REDIS_URL=redis://localhost:6379/0
Environment=DATA_DIR=$DATA_DIR
Environment=LOG_DIR=$LOG_DIR
Environment=MODELS_DIR=$INSTALL_DIR/models
Environment=PYTHONUNBUFFERED=1

ExecStart=$INSTALL_DIR/venv/bin/python services/video_processor.py

Restart=always
RestartSec=5

# Límites de recursos
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
EOF

    # Servicio de IA
    cat > /etc/systemd/system/cctv-ai-agent.service << EOF
[Unit]
Description=CCTV Command Center Pro - AI Agent
After=cctv-backend.service
Wants=cctv-backend.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_GROUP
WorkingDirectory=$INSTALL_DIR/ai-agent
Environment=PATH=$INSTALL_DIR/venv/bin
Environment=DATABASE_URL=postgresql://$POSTGRES_USER:$POSTGRES_PASS@localhost/$POSTGRES_DB
Environment=REDIS_URL=redis://localhost:6379/0
Environment=MODELS_DIR=$INSTALL_DIR/models
Environment=PYTHONUNBUFFERED=1

ExecStart=$INSTALL_DIR/venv/bin/python voice_agent.py

Restart=always
RestartSec=5

# Límites de recursos
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
EOF

    # Servicio de monitoreo de salud del sistema
    cat > /etc/systemd/system/cctv-health-monitor.service << EOF
[Unit]
Description=CCTV Command Center Pro - Health Monitor
After=cctv-backend.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_GROUP
WorkingDirectory=$INSTALL_DIR/backend
Environment=PATH=$INSTALL_DIR/venv/bin
Environment=DATABASE_URL=postgresql://$POSTGRES_USER:$POSTGRES_PASS@localhost/$POSTGRES_DB
Environment=LOG_DIR=$LOG_DIR
Environment=PYTHONUNBUFFERED=1

ExecStart=$INSTALL_DIR/venv/bin/python services/health_monitor.py

Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
EOF

    # Recargar systemd
    systemctl daemon-reload
    
    # Habilitar servicios
    systemctl enable cctv-backend.service
    systemctl enable cctv-video-processor.service
    systemctl enable cctv-ai-agent.service
    systemctl enable cctv-health-monitor.service
    
    print_success "Servicios systemd creados"
}

# Configurar firewall
setup_firewall() {
    print_status "Configurando firewall..."
    
    # Resetear reglas
    ufw --force reset
    
    # Políticas por defecto
    ufw default deny incoming
    ufw default allow outgoing
    
    # Permitir SSH
    ufw allow 22/tcp
    
    # Permitir HTTP/HTTPS
    ufw allow 80/tcp
    ufw allow 443/tcp
    
    # Permitir RTSP (cámaras)
    ufw allow 554/tcp
    ufw allow 554/udp
    
    # Permitir ONVIF
    ufw allow 8000/tcp
    ufw allow 8000/udp
    
    # Permitir puertos de cámaras comunes
    ufw allow 8080/tcp
    ufw allow 37777/tcp
    ufw allow 37778/tcp
    
    # Habilitar firewall
    ufw --force enable
    
    print_success "Firewall configurado"
}

# Configurar fail2ban
setup_fail2ban() {
    print_status "Configurando fail2ban..."
    
    cat > /etc/fail2ban/jail.local << 'FAIL2BAN_EOF'
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5
backend = systemd

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 3

[nginx-http-auth]
enabled = true
filter = nginx-http-auth
port = http,https
logpath = /var/log/nginx/error.log

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
port = http,https
logpath = /var/log/nginx/error.log
FAIL2BAN_EOF

    systemctl enable fail2ban
    systemctl restart fail2ban
    
    print_success "Fail2ban configurado"
}

# Crear script de backup
create_backup_script() {
    print_status "Creando script de backup..."
    
    cat > $INSTALL_DIR/scripts/backup.sh << 'BACKUP_EOF'
#!/bin/bash
# Script de backup para CCTV Command Center Pro

BACKUP_DIR="/var/backups/cctv-system"
DATA_DIR="/var/lib/cctv-system"
INSTALL_DIR="/opt/cctv-system"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/cctv_backup_$DATE.tar.gz"

# Crear directorio de backup si no existe
mkdir -p $BACKUP_DIR

# Backup de base de datos
echo "Creando backup de base de datos..."
pg_dump cctv_db > $BACKUP_DIR/db_backup_$DATE.sql

# Backup de configuraciones
echo "Creando backup de configuraciones..."
tar -czf $BACKUP_FILE \
    -C $INSTALL_DIR config \
    -C $DATA_DIR recordings thumbnails faces plates \
    -C $BACKUP_DIR db_backup_$DATE.sql

# Eliminar backup de BD temporal
rm $BACKUP_DIR/db_backup_$DATE.sql

# Eliminar backups antiguos (mantener 30 días)
find $BACKUP_DIR -name "cctv_backup_*.tar.gz" -mtime +30 -delete

echo "Backup completado: $BACKUP_FILE"
BACKUP_EOF

    chmod +x $INSTALL_DIR/scripts/backup.sh
    chown $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR/scripts/backup.sh
    
    # Agregar a crontab
    echo "0 2 * * * $INSTALL_DIR/scripts/backup.sh >> $LOG_DIR/backup.log 2>&1" | crontab -
    
    print_success "Script de backup creado"
}

# Crear script de restauración
create_restore_script() {
    print_status "Creando script de restauración..."
    
    cat > $INSTALL_DIR/scripts/restore.sh << 'RESTORE_EOF'
#!/bin/bash
# Script de restauración para CCTV Command Center Pro

BACKUP_FILE=$1

if [ -z "$BACKUP_FILE" ]; then
    echo "Uso: $0 <archivo_backup.tar.gz>"
    echo "Backups disponibles:"
    ls -la /var/backups/cctv-system/
    exit 1
fi

if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Archivo no encontrado: $BACKUP_FILE"
    exit 1
fi

# Detener servicios
systemctl stop cctv-backend
systemctl stop cctv-video-processor
systemctl stop cctv-ai-agent

echo "Restaurando desde: $BACKUP_FILE"

# Extraer backup
tar -xzf $BACKUP_FILE -C /

# Restaurar base de datos
if [ -f "/var/backups/cctv-system/db_backup_*.sql" ]; then
    echo "Restaurando base de datos..."
    sudo -u postgres psql cctv_db < /var/backups/cctv-system/db_backup_*.sql
fi

# Reiniciar servicios
systemctl start cctv-backend
systemctl start cctv-video-processor
systemctl start cctv-ai-agent

echo "Restauración completada"
RESTORE_EOF

    chmod +x $INSTALL_DIR/scripts/restore.sh
    chown $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR/scripts/restore.sh
    
    print_success "Script de restauración creado"
}

# Crear archivo de configuración de entorno
create_env_file() {
    print_status "Creando archivo de configuración..."
    
    cat > $INSTALL_DIR/.env << EOF
# CCTV Command Center Pro - Configuración

# Base de datos
DATABASE_URL=postgresql://$POSTGRES_USER:$POSTGRES_PASS@localhost:5432/$POSTGRES_DB

# Seguridad
SECRET_KEY=$JWT_SECRET
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Directorios
DATA_DIR=$DATA_DIR
LOG_DIR=$LOG_DIR
MODELS_DIR=$INSTALL_DIR/models
BACKUP_DIR=$BACKUP_DIR

# Configuración de video
MAX_CAMERAS=128
VIDEO_CODEC=h264
VIDEO_QUALITY=high
RECORDING_RETENTION_DAYS=30

# Configuración de IA
AI_ENABLED=true
FACE_RECOGNITION_ENABLED=true
LPR_ENABLED=true
WEAPON_DETECTION_ENABLED=true
BEHAVIOR_ANALYSIS_ENABLED=true

# Configuración de voz
VOICE_ENABLED=true
DEFAULT_LANGUAGE=es
WAKE_WORDS=asistente,cctv,centro de comando

# Notificaciones
EMAIL_NOTIFICATIONS=false
PUSH_NOTIFICATIONS=true

# Modo debug
DEBUG=false
LOG_LEVEL=INFO
EOF

    chown $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR/.env
    chmod 600 $INSTALL_DIR/.env
    
    print_success "Archivo de configuración creado"
}

# Compilar frontend
build_frontend() {
    print_status "Compilando frontend..."
    
    cd $INSTALL_DIR/frontend
    
    # Instalar dependencias
    npm install
    
    # Compilar para producción
    npm run build
    
    # Copiar archivos compilados
    cp -r dist $INSTALL_DIR/frontend/
    
    chown -R $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR/frontend/dist
    
    print_success "Frontend compilado"
}

# Función principal de instalación
main_install() {
    clear
    echo -e "${BLUE}"
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                                                                ║"
    echo "║         CCTV Command Center Pro - Instalador v1.0             ║"
    echo "║                                                                ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
    
    print_status "Iniciando instalación en Ubuntu Server..."
    echo ""
    
    check_root
    check_ubuntu_version
    update_system
    install_system_deps
    install_docker
    create_service_user
    setup_postgresql
    setup_redis
    create_directories
    install_python_deps
    download_ai_models
    setup_nginx
    create_systemd_services
    setup_firewall
    setup_fail2ban
    create_backup_script
    create_restore_script
    create_env_file
    
    echo ""
    print_success "¡Instalación completada exitosamente!"
    echo ""
    echo -e "${GREEN}Información de acceso:${NC}"
    echo "  - URL: http://$(hostname -I | awk '{print $1}')"
    echo "  - Usuario admin: admin"
    echo "  - Contraseña admin: admin123"
    echo ""
    echo -e "${YELLOW}IMPORTANTE: Cambie la contraseña por defecto después del primer inicio de sesión${NC}"
    echo ""
    echo -e "${BLUE}Comandos útiles:${NC}"
    echo "  - Iniciar servicios:   systemctl start cctv-backend cctv-video-processor cctv-ai-agent"
    echo "  - Ver estado:          systemctl status cctv-backend"
    echo "  - Ver logs:            journalctl -u cctv-backend -f"
    echo "  - Crear backup:        /opt/cctv-system/scripts/backup.sh"
    echo "  - Restaurar backup:    /opt/cctv-system/scripts/restore.sh <archivo>"
    echo ""
    echo -e "${GREEN}El sistema está listo para usar!${NC}"
}

# Ejecutar instalación
main_install
