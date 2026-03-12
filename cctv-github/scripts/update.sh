#!/bin/bash
# =============================================================================
# CCTV Command Center Pro - Script de Actualización desde GitHub
# =============================================================================
# Actualiza el sistema a la última versión disponible en GitHub
# =============================================================================

set -e

# ============================================
# CONFIGURACIÓN
# ============================================
GITHUB_REPO="tuusuario/cctv-command-center"
GITHUB_RAW="https://raw.githubusercontent.com/${GITHUB_REPO}"
INSTALL_DIR="/opt/cctv-system"
BACKUP_DIR="/var/backups/cctv-system"

# ============================================
# COLORES
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

print_banner() {
    echo -e "${CYAN}"
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                                                                ║"
    echo "║         🔄 CCTV Command Center Pro - Actualizador             ║"
    echo "║                                                                ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

print_status() { echo -e "${BLUE}[*]${NC} $1"; }
print_success() { echo -e "${GREEN}[✓]${NC} $1"; }
print_error() { echo -e "${RED}[✗]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[!]${NC} $1"; }
print_info() { echo -e "${CYAN}[i]${NC} $1"; }

# ============================================
# VERIFICACIONES
# ============================================
check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "Este script debe ejecutarse como root"
        exit 1
    fi
}

check_installation() {
    if [ ! -d "$INSTALL_DIR" ]; then
        print_error "CCTV Command Center Pro no está instalado"
        print_info "Instala primero con: curl -fsSL ... | sudo bash"
        exit 1
    fi
}

# ============================================
# BACKUP
# ============================================
create_backup() {
    print_status "Creando backup antes de actualizar..."
    
    mkdir -p $BACKUP_DIR
    
    local backup_file="$BACKUP_DIR/pre-update-$(date +%Y%m%d-%H%M%S).tar.gz"
    
    tar -czf $backup_file \
        -C $INSTALL_DIR .env \
        -C $INSTALL_DIR docker-compose.yml \
        -C $INSTALL_DIR config 2>/dev/null || true
    
    print_success "Backup creado: $backup_file"
}

# ============================================
# OBTENER VERSIÓN
# ============================================
get_latest_version() {
    print_status "Verificando última versión..."
    
    local latest=$(curl -s "https://api.github.com/repos/${GITHUB_REPO}/releases/latest" | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
    
    if [ -z "$latest" ]; then
        print_error "No se pudo obtener la última versión"
        exit 1
    fi
    
    echo $latest
}

get_current_version() {
    if [ -f "$INSTALL_DIR/.version" ]; then
        cat $INSTALL_DIR/.version
    else
        echo "unknown"
    fi
}

# ============================================
# ACTUALIZACIÓN DOCKER
# ============================================
update_docker() {
    print_status "Actualizando instalación Docker..."
    
    cd $INSTALL_DIR
    
    # Descargar nueva docker-compose.yml
    print_status "Descargando nueva configuración..."
    curl -fsSL "${GITHUB_RAW}/main/docker/docker-compose.yml" -o docker-compose.yml.new
    
    # Backup de configuración actual
    cp docker-compose.yml docker-compose.yml.backup
    
    # Aplicar nueva configuración
    mv docker-compose.yml.new docker-compose.yml
    
    # Descargar nueva imagen
    print_status "Descargando nuevas imágenes..."
    docker-compose pull
    
    # Reiniciar servicios
    print_status "Reiniciando servicios..."
    docker-compose down
    docker-compose up -d
    
    # Esperar a que inicien
    sleep 20
    
    # Verificar estado
    if docker-compose ps | grep -q "Up"; then
        print_success "Servicios actualizados correctamente"
        rm docker-compose.yml.backup
    else
        print_error "Error al actualizar servicios"
        print_info "Restaurando backup..."
        mv docker-compose.yml.backup docker-compose.yml
        docker-compose up -d
        exit 1
    fi
}

# ============================================
# ACTUALIZACIÓN NATIVA
# ============================================
update_native() {
    print_status "Actualizando instalación nativa..."
    
    cd $INSTALL_DIR
    
    # Actualizar código
    print_status "Descargando actualizaciones..."
    
    # Backend
    curl -fsSL "${GITHUB_RAW}/main/backend/main.py" -o backend/main.py
    curl -fsSL "${GITHUB_RAW}/main/backend/requirements.txt" -o backend/requirements.txt
    
    # AI Agent
    curl -fsSL "${GITHUB_RAW}/main/ai-agent/voice_agent.py" -o ai-agent/voice_agent.py
    
    # Actualizar dependencias
    print_status "Actualizando dependencias..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r backend/requirements.txt --upgrade
    
    # Reiniciar servicios
    print_status "Reiniciando servicios..."
    systemctl restart cctv-backend cctv-video-processor cctv-ai-agent
    
    # Verificar estado
    sleep 5
    if systemctl is-active --quiet cctv-backend; then
        print_success "Servicios actualizados correctamente"
    else
        print_error "Error al actualizar servicios"
        exit 1
    fi
}

# ============================================
# LIMPIEZA
# ============================================
cleanup() {
    print_status "Limpiando archivos temporales..."
    
    if [ "$INSTALL_MODE" = "docker" ]; then
        docker system prune -f
    fi
    
    # Limpiar logs antiguos
    find $LOG_DIR -name "*.log" -mtime +30 -delete 2>/dev/null || true
    
    # Limpiar backups antiguos
    find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete 2>/dev/null || true
    
    print_success "Limpieza completada"
}

# ============================================
# FUNCIÓN PRINCIPAL
# ============================================
main() {
    print_banner
    
    check_root
    check_installation
    
    # Detectar modo de instalación
    if [ -f "$INSTALL_DIR/docker-compose.yml" ]; then
        INSTALL_MODE="docker"
    else
        INSTALL_MODE="native"
    fi
    
    print_info "Modo de instalación detectado: $INSTALL_MODE"
    
    # Obtener versiones
    CURRENT_VERSION=$(get_current_version)
    LATEST_VERSION=$(get_latest_version)
    
    print_info "Versión actual: $CURRENT_VERSION"
    print_info "Última versión: $LATEST_VERSION"
    
    if [ "$CURRENT_VERSION" = "$LATEST_VERSION" ]; then
        print_success "Ya tienes la última versión instalada"
        exit 0
    fi
    
    # Confirmar actualización
    echo ""
    read -p "¿Deseas actualizar a $LATEST_VERSION? (s/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        print_info "Actualización cancelada"
        exit 0
    fi
    
    # Crear backup
    create_backup
    
    # Actualizar según modo
    case $INSTALL_MODE in
        docker)
            update_docker
            ;;
        native)
            update_native
            ;;
    esac
    
    # Guardar nueva versión
    echo $LATEST_VERSION > $INSTALL_DIR/.version
    
    # Limpieza
    cleanup
    
    # Mensaje final
    print_banner
    print_success "¡Actualización completada exitosamente!"
    echo ""
    print_info "Versión actualizada: $LATEST_VERSION"
    echo ""
    print_info "Notas de la versión:"
    curl -s "https://api.github.com/repos/${GITHUB_REPO}/releases/latest" | grep '"body":' | head -1 | sed -E 's/.*"body": "([^"]+)".*/\1/' | head -20
    echo ""
    print_info "Ver logs: $INSTALL_DIR/logs/"
}

# ============================================
# EJECUCIÓN
# ============================================
main
