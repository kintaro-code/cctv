#!/bin/bash
# =============================================================================
# CCTV Command Center Pro - Script de Instalación desde GitHub
# =============================================================================
# Este script descarga e instala el sistema CCTV completo desde GitHub
# Compatible con: Ubuntu 22.04, 24.04, 26.04, Debian 11/12
# =============================================================================

set -e

# ============================================
# CONFIGURACIÓN
# ============================================
GITHUB_REPO="tuusuario/cctv-command-center"
GITHUB_RAW="https://raw.githubusercontent.com/${GITHUB_REPO}"
GITHUB_RELEASES="https://github.com/${GITHUB_REPO}/releases/download"
INSTALL_DIR="/opt/cctv-system"
DATA_DIR="/var/lib/cctv-system"
LOG_DIR="/var/log/cctv-system"
SERVICE_USER="cctv"
SERVICE_GROUP="cctv"

# Detectar versión a instalar
VERSION="${CCTV_VERSION:-latest}"
if [ "$VERSION" = "latest" ]; then
    VERSION=$(curl -s "https://api.github.com/repos/${GITHUB_REPO}/releases/latest" | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
    if [ -z "$VERSION" ]; then
        VERSION="v1.0.0"
    fi
fi

# ============================================
# COLORES
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'
BOLD='\033[1m'

# ============================================
# FUNCIONES DE UTILIDAD
# ============================================
print_banner() {
    clear
    echo -e "${CYAN}"
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                                                                ║"
    echo "║         🎥 CCTV Command Center Pro - Instalador               ║"
    echo "║                                                                ║"
    echo "║              Versión: ${VERSION}                              ║"
    echo "║                                                                ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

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

print_info() {
    echo -e "${CYAN}[i]${NC} $1"
}

# ============================================
# VERIFICACIONES
# ============================================
check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "Este script debe ejecutarse como root o con sudo"
        print_info "Ejecuta: curl -fsSL ... | sudo bash"
        exit 1
    fi
}

check_os() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$NAME
        VER=$VERSION_ID
    else
        print_error "No se pudo detectar el sistema operativo"
        exit 1
    fi

    case $OS in
        "Ubuntu")
            if [[ ! "$VER" =~ ^(22.04|24.04|26.04)$ ]]; then
                print_warning "Versión de Ubuntu no probada: $VER"
                print_info "Versiones soportadas: 22.04, 24.04, 26.04"
                read -p "¿Continuar de todos modos? (s/N): " -n 1 -r
                echo
                if [[ ! $REPLY =~ ^[Ss]$ ]]; then
                    exit 1
                fi
            fi
            ;;
        "Debian GNU/Linux")
            if [[ ! "$VER" =~ ^(11|12)$ ]]; then
                print_warning "Versión de Debian no probada: $VER"
                print_info "Versiones soportadas: 11, 12"
                read -p "¿Continuar de todos modos? (s/N): " -n 1 -r
                echo
                if [[ ! $REPLY =~ ^[Ss]$ ]]; then
                    exit 1
                fi
            fi
            ;;
        *)
            print_error "Sistema operativo no soportado: $OS"
            exit 1
            ;;
    esac

    print_success "Sistema operativo compatible: $OS $VER"
}

check_internet() {
    print_status "Verificando conexión a internet..."
    if ! ping -c 1 github.com &> /dev/null; then
        print_error "No hay conexión a internet"
        exit 1
    fi
    print_success "Conexión a internet OK"
}

check_ports() {
    print_status "Verificando puertos disponibles..."
    
    local ports=(80 443 5432 6379 8000)
    for port in "${ports[@]}"; do
        if ss -tuln | grep -q ":$port "; then
            print_warning "Puerto $port está en uso"
        fi
    done
}

# ============================================
# INSTALACIÓN DE DEPENDENCIAS
# ============================================
install_dependencies() {
    print_status "Instalando dependencias del sistema..."
    
    export DEBIAN_FRONTEND=noninteractive
    
    apt-get update
    apt-get install -y \
        curl \
        wget \
        git \
        jq \
        ca-certificates \
        gnupg \
        lsb-release \
        software-properties-common \
        apt-transport-https \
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
        ffmpeg \
        libsm6 \
        libxext6 \
        libxrender-dev \
        libgomp1 \
        libglib2.0-0 \
        libgl1-mesa-glx \
        v4l-utils \
        htop \
        iotop \
        smartmontools \
        fail2ban \
        ufw \
        nginx
    
    print_success "Dependencias instaladas"
}

install_docker() {
    print_status "Instalando Docker..."
    
    if command -v docker &> /dev/null; then
        print_warning "Docker ya está instalado"
        docker --version
        return
    fi
    
    # Instalar Docker oficial
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    
    # Agregar usuario al grupo docker
    usermod -aG docker $SERVICE_USER 2>/dev/null || true
    
    # Habilitar servicio
    systemctl enable docker
    systemctl start docker
    
    print_success "Docker instalado"
}

install_docker_compose() {
    print_status "Instalando Docker Compose..."
    
    if command -v docker-compose &> /dev/null; then
        print_warning "Docker Compose ya está instalado"
        return
    fi
    
    # Instalar plugin de Docker Compose
    DOCKER_CONFIG=${DOCKER_CONFIG:-$HOME/.docker}
    mkdir -p $DOCKER_CONFIG/cli-plugins
    curl -SL https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-linux-x86_64 -o $DOCKER_CONFIG/cli-plugins/docker-compose
    chmod +x $DOCKER_CONFIG/cli-plugins/docker-compose
    
    # También instalar como comando independiente
    curl -L "https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    
    print_success "Docker Compose instalado"
}

# ============================================
# CONFIGURACIÓN DEL SISTEMA
# ============================================
create_user() {
    print_status "Creando usuario de servicio..."
    
    if id "$SERVICE_USER" &>/dev/null; then
        print_warning "Usuario $SERVICE_USER ya existe"
    else
        useradd -r -s /bin/false -d $INSTALL_DIR -m -U $SERVICE_USER
        print_success "Usuario $SERVICE_USER creado"
    fi
    
    # Agregar a grupos necesarios
    usermod -aG video $SERVICE_USER
    usermod -aG audio $SERVICE_USER
    usermod -aG docker $SERVICE_USER
}

create_directories() {
    print_status "Creando directorios..."
    
    mkdir -p $INSTALL_DIR/{backend,frontend,ai-agent,docker,config,models,scripts}
    mkdir -p $DATA_DIR/{recordings,thumbnails,exports,faces,plates,backups}
    mkdir -p $LOG_DIR
    
    chown -R $SERVICE_USER:$SERVICE_GROUP $INSTALL_DIR
    chown -R $SERVICE_USER:$SERVICE_GROUP $DATA_DIR
    chown -R $SERVICE_USER:$SERVICE_GROUP $LOG_DIR
    
    chmod 755 $INSTALL_DIR
    chmod 750 $DATA_DIR
    chmod 755 $LOG_DIR
    
    print_success "Directorios creados"
}

# ============================================
# DESCARGA DESDE GITHUB
# ============================================
download_from_github() {
    print_status "Descargando CCTV Command Center Pro ${VERSION} desde GitHub..."
    
    cd /tmp
    
    # Descargar archivos principales
    local files=(
        "docker/docker-compose.yml"
        "docker/Dockerfile.backend"
        "docker/Dockerfile.frontend"
        "docker/nginx.conf"
        "backend/requirements.txt"
        "backend/main.py"
        "ai-agent/voice_agent.py"
        ".env.example"
    )
    
    for file in "${files[@]}"; do
        print_status "Descargando ${file}..."
        curl -fsSL "${GITHUB_RAW}/main/${file}" -o "/tmp/cctv-download/$(basename $file)" || \
        curl -fsSL "${GITHUB_RAW}/${VERSION}/${file}" -o "/tmp/cctv-download/$(basename $file)"
    done
    
    print_success "Archivos descargados"
}

download_release_assets() {
    print_status "Descargando assets del release ${VERSION}..."
    
    cd /tmp
    
    # Intentar descargar desde releases
    local release_url="${GITHUB_RELEASES}/${VERSION}"
    
    # Descargar docker-compose.yml
    curl -fsSL "${release_url}/docker-compose.yml" -o docker-compose.yml 2>/dev/null || \
        curl -fsSL "${GITHUB_RAW}/main/docker/docker-compose.yml" -o docker-compose.yml
    
    # Descargar .env.example
    curl -fsSL "${release_url}/.env.example" -o .env.example 2>/dev/null || \
        curl -fsSL "${GITHUB_RAW}/main/.env.example" -o .env.example
    
    print_success "Assets del release descargados"
}

# ============================================
# INSTALACIÓN
# ============================================
install_docker_mode() {
    print_banner
    print_info "Modo de instalación: Docker Compose"
    
    cd $INSTALL_DIR
    
    # Descargar archivos de Docker
    print_status "Descargando configuración de Docker..."
    curl -fsSL "${GITHUB_RAW}/main/docker/docker-compose.yml" -o docker-compose.yml
    curl -fsSL "${GITHUB_RAW}/main/docker/.env.example" -o .env.example
    curl -fsSL "${GITHUB_RAW}/main/docker/nginx.conf" -o nginx.conf
    
    # Crear .env
    print_status "Configurando variables de entorno..."
    cp .env.example .env
    
    # Generar secret keys
    SECRET_KEY=$(openssl rand -base64 64)
    POSTGRES_PASSWORD=$(openssl rand -base64 32)
    
    sed -i "s|SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|" .env
    sed -i "s|POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=${POSTGRES_PASSWORD}|" .env
    sed -i "s|DATA_DIR=.*|DATA_DIR=${DATA_DIR}|" .env
    sed -i "s|LOG_DIR=.*|LOG_DIR=${LOG_DIR}|" .env
    
    # Iniciar servicios
    print_status "Iniciando servicios con Docker Compose..."
    docker-compose pull
    docker-compose up -d
    
    # Esperar a que los servicios estén listos
    print_status "Esperando a que los servicios inicien..."
    sleep 30
    
    # Verificar estado
    if docker-compose ps | grep -q "Up"; then
        print_success "Servicios iniciados correctamente"
    else
        print_error "Algunos servicios no iniciaron correctamente"
        docker-compose logs
        exit 1
    fi
}

install_native_mode() {
    print_banner
    print_info "Modo de instalación: Nativo (Ubuntu/Debian)"
    
    # Instalar PostgreSQL
    print_status "Instalando PostgreSQL..."
    apt-get install -y postgresql postgresql-contrib
    systemctl enable postgresql
    systemctl start postgresql
    
    # Instalar Redis
    print_status "Instalando Redis..."
    apt-get install -y redis-server
    systemctl enable redis-server
    systemctl start redis-server
    
    # Configurar PostgreSQL
    local pg_pass=$(openssl rand -base64 32)
    sudo -u postgres psql << EOF
CREATE USER ${SERVICE_USER} WITH PASSWORD '${pg_pass}';
CREATE DATABASE cctv_db OWNER ${SERVICE_USER};
GRANT ALL PRIVILEGES ON DATABASE cctv_db TO ${SERVICE_USER};
\q
EOF
    
    # Descargar código
    print_status "Descargando código fuente..."
    cd $INSTALL_DIR
    
    # Backend
    mkdir -p backend
    curl -fsSL "${GITHUB_RAW}/main/backend/main.py" -o backend/main.py
    curl -fsSL "${GITHUB_RAW}/main/backend/requirements.txt" -o backend/requirements.txt
    
    # AI Agent
    mkdir -p ai-agent
    curl -fsSL "${GITHUB_RAW}/main/ai-agent/voice_agent.py" -o ai-agent/voice_agent.py
    
    # Frontend
    mkdir -p frontend/dist
    curl -fsSL "${GITHUB_RELEASES}/${VERSION}/frontend-dist.tar.gz" -o frontend-dist.tar.gz 2>/dev/null || \
        print_warning "No se pudo descargar frontend pre-compilado"
    
    # Instalar dependencias Python
    print_status "Instalando dependencias Python..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r backend/requirements.txt
    
    # Crear servicios systemd
    create_systemd_services
    
    # Iniciar servicios
    print_status "Iniciando servicios..."
    systemctl daemon-reload
    systemctl enable cctv-backend cctv-video-processor cctv-ai-agent
    systemctl start cctv-backend cctv-video-processor cctv-ai-agent
}

create_systemd_services() {
    print_status "Creando servicios systemd..."
    
    # Backend
    cat > /etc/systemd/system/cctv-backend.service << EOF
[Unit]
Description=CCTV Command Center Pro - Backend
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_GROUP
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/venv/bin
Environment=DATABASE_URL=postgresql://$SERVICE_USER:@localhost:5432/cctv_db
Environment=SECRET_KEY=$(openssl rand -base64 64)
Environment=REDIS_URL=redis://localhost:6379/0
ExecStart=$INSTALL_DIR/venv/bin/uvicorn backend.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

    # AI Agent
    cat > /etc/systemd/system/cctv-ai-agent.service << EOF
[Unit]
Description=CCTV Command Center Pro - AI Agent
After=cctv-backend.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_GROUP
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/venv/bin
ExecStart=$INSTALL_DIR/venv/bin/python ai-agent/voice_agent.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
}

# ============================================
# CONFIGURACIÓN POST-INSTALACIÓN
# ============================================
configure_firewall() {
    print_status "Configurando firewall..."
    
    ufw --force reset
    ufw default deny incoming
    ufw default allow outgoing
    
    # Puertos esenciales
    ufw allow 22/tcp    # SSH
    ufw allow 80/tcp    # HTTP
    ufw allow 443/tcp   # HTTPS
    
    # Puertos de cámaras
    ufw allow 554/tcp   # RTSP
    ufw allow 554/udp
    ufw allow 8000/tcp  # API
    ufw allow 8080/tcp  # ONVIF
    
    ufw --force enable
    
    print_success "Firewall configurado"
}

configure_nginx() {
    print_status "Configurando Nginx..."
    
    curl -fsSL "${GITHUB_RAW}/main/docker/nginx.conf" -o /etc/nginx/sites-available/cctv-system
    
    ln -sf /etc/nginx/sites-available/cctv-system /etc/nginx/sites-enabled/
    rm -f /etc/nginx/sites-enabled/default
    
    nginx -t
    systemctl restart nginx
    systemctl enable nginx
    
    print_success "Nginx configurado"
}

# ============================================
# VERIFICACIÓN FINAL
# ============================================
verify_installation() {
    print_status "Verificando instalación..."
    
    local all_good=true
    
    # Verificar servicios Docker
    if [ "$INSTALL_MODE" = "docker" ]; then
        cd $INSTALL_DIR
        if ! docker-compose ps | grep -q "Up"; then
            print_error "Servicios Docker no están ejecutándose"
            all_good=false
        fi
    else
        # Verificar servicios systemd
        for service in cctv-backend cctv-video-processor cctv-ai-agent; do
            if ! systemctl is-active --quiet $service; then
                print_error "Servicio $service no está ejecutándose"
                all_good=false
            fi
        done
    fi
    
    # Verificar puertos
    if ! ss -tuln | grep -q ":80 "; then
        print_warning "Puerto 80 no está escuchando"
    fi
    
    if $all_good; then
        print_success "Verificación completada exitosamente"
        return 0
    else
        print_error "Algunos servicios no están funcionando correctamente"
        return 1
    fi
}

# ============================================
# MENÚ PRINCIPAL
# ============================================
show_menu() {
    print_banner
    echo "Selecciona el modo de instalación:"
    echo ""
    echo "  1) Docker Compose (Recomendado)"
    echo "     - Fácil instalación y actualización"
    echo "     - Aislamiento de servicios"
    echo "     - Ideal para la mayoría de usuarios"
    echo ""
    echo "  2) Instalación Nativa"
    echo "     - Mayor rendimiento"
    echo "     - Control total del sistema"
    echo "     - Para usuarios avanzados"
    echo ""
    echo "  3) Salir"
    echo ""
    read -p "Selecciona una opción (1-3): " choice
    
    case $choice in
        1) INSTALL_MODE="docker" ;;
        2) INSTALL_MODE="native" ;;
        3) exit 0 ;;
        *) 
            print_error "Opción inválida"
            exit 1
            ;;
    esac
}

# ============================================
# INSTALACIÓN COMPLETA
# ============================================
main() {
    # Verificaciones iniciales
    check_root
    check_os
    check_internet
    
    # Mostrar menú si no se especificó modo
    if [ -z "$INSTALL_MODE" ]; then
        show_menu
    fi
    
    # Instalación según modo
    case $INSTALL_MODE in
        docker)
            install_dependencies
            install_docker
            install_docker_compose
            create_user
            create_directories
            install_docker_mode
            configure_firewall
            ;;
        native)
            install_dependencies
            create_user
            create_directories
            install_native_mode
            configure_firewall
            configure_nginx
            ;;
    esac
    
    # Verificación final
    verify_installation
    
    # Mensaje final
    print_banner
    print_success "¡Instalación completada exitosamente!"
    echo ""
    print_info "Accede al sistema:"
    echo "  🌐 URL: http://$(hostname -I | awk '{print $1}')"
    echo "  👤 Usuario: admin"
    echo "  🔑 Contraseña: admin123"
    echo ""
    print_warning "⚠️  IMPORTANTE: Cambia la contraseña por defecto inmediatamente"
    echo ""
    print_info "Comandos útiles:"
    if [ "$INSTALL_MODE" = "docker" ]; then
        echo "  Ver logs:    docker-compose logs -f"
        echo "  Actualizar:  docker-compose pull && docker-compose up -d"
        echo "  Detener:     docker-compose down"
    else
        echo "  Ver logs:    journalctl -u cctv-backend -f"
        echo "  Estado:      systemctl status cctv-backend"
        echo "  Reiniciar:   systemctl restart cctv-backend"
    fi
    echo ""
    print_info "Documentación: https://docs.cctv-command.center"
    print_info "Soporte: https://github.com/${GITHUB_REPO}/issues"
    echo ""
}

# ============================================
# EJECUCIÓN
# ============================================

# Permitir especificar modo vía variable de entorno
if [ -n "$CCTV_INSTALL_MODE" ]; then
    INSTALL_MODE="$CCTV_INSTALL_MODE"
fi

# Ejecutar instalación
main
