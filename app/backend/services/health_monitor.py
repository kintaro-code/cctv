#!/usr/bin/env python3
"""
Monitor de Salud del Sistema para CCTV Command Center Pro
Monitorea discos, CPU, memoria, temperatura y estado de servicios
"""

import json
import logging
import os
import subprocess
import time
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

import psutil
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/cctv-system/health_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class DiskHealth:
    """Información de salud de disco"""
    device: str
    model: str
    total_gb: float
    used_gb: float
    free_gb: float
    usage_percent: float
    temperature: Optional[int] = None
    smart_status: str = 'unknown'
    health_status: str = 'good'  # good, warning, critical
    bad_sectors: int = 0
    power_on_hours: int = 0
    estimated_life_percent: Optional[float] = None

@dataclass
class SystemHealth:
    """Información general de salud del sistema"""
    timestamp: str
    cpu_percent: float
    cpu_count: int
    cpu_freq_mhz: float
    memory_total_gb: float
    memory_used_gb: float
    memory_percent: float
    swap_total_gb: float
    swap_used_gb: float
    swap_percent: float
    load_average: List[float]
    boot_time: str
    uptime_days: float

@dataclass
class NetworkStats:
    """Estadísticas de red"""
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    errors_in: int
    errors_out: int
    drop_in: int
    drop_out: int

@dataclass
class CameraStatus:
    """Estado de cámaras"""
    total: int
    online: int
    offline: int
    recording: int
    ai_enabled: int

class HealthMonitor:
    """Monitor de salud del sistema CCTV"""
    
    def __init__(self):
        self.running = False
        self.check_interval = 60  # segundos
        self.alert_thresholds = {
            'cpu_warning': 70,
            'cpu_critical': 90,
            'memory_warning': 80,
            'memory_critical': 95,
            'disk_warning': 80,
            'disk_critical': 95,
            'temperature_warning': 60,
            'temperature_critical': 75,
        }
        
    def get_disk_health(self) -> List[DiskHealth]:
        """Obtener información de salud de discos"""
        disks = []
        
        try:
            # Obtener particiones
            partitions = psutil.disk_partitions()
            
            for partition in partitions:
                if partition.fstype == '':
                    continue
                
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    
                    disk = DiskHealth(
                        device=partition.device,
                        model=self._get_disk_model(partition.device),
                        total_gb=usage.total / (1024**3),
                        used_gb=usage.used / (1024**3),
                        free_gb=usage.free / (1024**3),
                        usage_percent=usage.percent,
                        health_status=self._get_disk_status(usage.percent)
                    )
                    
                    # Intentar obtener información S.M.A.R.T.
                    smart_info = self._get_smart_info(partition.device)
                    if smart_info:
                        disk.temperature = smart_info.get('temperature')
                        disk.smart_status = smart_info.get('status', 'unknown')
                        disk.bad_sectors = smart_info.get('bad_sectors', 0)
                        disk.power_on_hours = smart_info.get('power_on_hours', 0)
                        disk.estimated_life_percent = smart_info.get('life_percent')
                    
                    disks.append(disk)
                    
                except Exception as e:
                    logger.warning(f"Error leyendo disco {partition.device}: {e}")
            
        except Exception as e:
            logger.error(f"Error obteniendo información de discos: {e}")
        
        return disks
    
    def _get_disk_model(self, device: str) -> str:
        """Obtener modelo del disco"""
        try:
            # Remover número de partición
            base_device = device.rstrip('0123456789')
            
            result = subprocess.run(
                ['smartctl', '-i', base_device],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            for line in result.stdout.split('\n'):
                if 'Model Number' in line or 'Device Model' in line:
                    return line.split(':')[1].strip()
            
            return 'Unknown'
            
        except:
            return 'Unknown'
    
    def _get_smart_info(self, device: str) -> Optional[Dict]:
        """Obtener información S.M.A.R.T. del disco"""
        try:
            base_device = device.rstrip('0123456789')
            
            result = subprocess.run(
                ['smartctl', '-a', base_device],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            info = {
                'temperature': None,
                'status': 'unknown',
                'bad_sectors': 0,
                'power_on_hours': 0,
                'life_percent': None
            }
            
            for line in result.stdout.split('\n'):
                # Temperatura
                if 'Temperature' in line and 'Celsius' in line:
                    try:
                        info['temperature'] = int(line.split()[9])
                    except:
                        pass
                
                # Estado general
                if 'SMART overall-health' in line:
                    if 'PASSED' in line:
                        info['status'] = 'passed'
                    else:
                        info['status'] = 'failed'
                
                # Sectores reasignados
                if 'Reallocated_Sector_Ct' in line or '5 Reallocated' in line:
                    try:
                        info['bad_sectors'] = int(line.split()[-1])
                    except:
                        pass
                
                # Horas de encendido
                if 'Power_On_Hours' in line or '9 Power' in line:
                    try:
                        info['power_on_hours'] = int(line.split()[-1])
                    except:
                        pass
                
                # Porcentaje de vida útil (SSD)
                if 'Wear_Leveling_Count' in line or 'Percent_Lifetime_Used' in line:
                    try:
                        info['life_percent'] = 100 - int(line.split()[-1])
                    except:
                        pass
            
            return info
            
        except Exception as e:
            logger.debug(f"No se pudo obtener S.M.A.R.T. de {device}: {e}")
            return None
    
    def _get_disk_status(self, usage_percent: float) -> str:
        """Determinar estado del disco basado en uso"""
        if usage_percent >= self.alert_thresholds['disk_critical']:
            return 'critical'
        elif usage_percent >= self.alert_thresholds['disk_warning']:
            return 'warning'
        return 'good'
    
    def get_system_health(self) -> SystemHealth:
        """Obtener información general de salud del sistema"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            # Memoria
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            # Carga promedio
            load_avg = list(os.getloadavg()) if hasattr(os, 'getloadavg') else [0, 0, 0]
            
            # Tiempo de arranque
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            
            return SystemHealth(
                timestamp=datetime.now().isoformat(),
                cpu_percent=cpu_percent,
                cpu_count=cpu_count,
                cpu_freq_mhz=cpu_freq.current if cpu_freq else 0,
                memory_total_gb=memory.total / (1024**3),
                memory_used_gb=memory.used / (1024**3),
                memory_percent=memory.percent,
                swap_total_gb=swap.total / (1024**3),
                swap_used_gb=swap.used / (1024**3),
                swap_percent=swap.percent,
                load_average=load_avg,
                boot_time=boot_time.isoformat(),
                uptime_days=uptime.total_seconds() / 86400
            )
            
        except Exception as e:
            logger.error(f"Error obteniendo salud del sistema: {e}")
            return None
    
    def get_network_stats(self) -> NetworkStats:
        """Obtener estadísticas de red"""
        try:
            net_io = psutil.net_io_counters()
            
            return NetworkStats(
                bytes_sent=net_io.bytes_sent,
                bytes_recv=net_io.bytes_recv,
                packets_sent=net_io.packets_sent,
                packets_recv=net_io.packets_recv,
                errors_in=net_io.errin,
                errors_out=net_io.errout,
                drop_in=net_io.dropin,
                drop_out=net_io.dropout
            )
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas de red: {e}")
            return None
    
    def get_camera_status(self) -> CameraStatus:
        """Obtener estado de cámaras"""
        try:
            # En producción, consultar desde la base de datos
            # Por ahora, retornar datos de ejemplo
            return CameraStatus(
                total=16,
                online=14,
                offline=2,
                recording=12,
                ai_enabled=8
            )
            
        except Exception as e:
            logger.error(f"Error obteniendo estado de cámaras: {e}")
            return None
    
    def check_alerts(self, system_health: SystemHealth, disks: List[DiskHealth]) -> List[Dict]:
        """Verificar condiciones de alerta"""
        alerts = []
        
        # Alertas de CPU
        if system_health.cpu_percent >= self.alert_thresholds['cpu_critical']:
            alerts.append({
                'type': 'cpu_critical',
                'severity': 'critical',
                'message': f'Uso de CPU crítico: {system_health.cpu_percent:.1f}%',
                'value': system_health.cpu_percent
            })
        elif system_health.cpu_percent >= self.alert_thresholds['cpu_warning']:
            alerts.append({
                'type': 'cpu_warning',
                'severity': 'warning',
                'message': f'Uso de CPU alto: {system_health.cpu_percent:.1f}%',
                'value': system_health.cpu_percent
            })
        
        # Alertas de memoria
        if system_health.memory_percent >= self.alert_thresholds['memory_critical']:
            alerts.append({
                'type': 'memory_critical',
                'severity': 'critical',
                'message': f'Uso de memoria crítico: {system_health.memory_percent:.1f}%',
                'value': system_health.memory_percent
            })
        elif system_health.memory_percent >= self.alert_thresholds['memory_warning']:
            alerts.append({
                'type': 'memory_warning',
                'severity': 'warning',
                'message': f'Uso de memoria alto: {system_health.memory_percent:.1f}%',
                'value': system_health.memory_percent
            })
        
        # Alertas de disco
        for disk in disks:
            if disk.usage_percent >= self.alert_thresholds['disk_critical']:
                alerts.append({
                    'type': 'disk_critical',
                    'severity': 'critical',
                    'message': f'Disco {disk.device} casi lleno: {disk.usage_percent:.1f}%',
                    'device': disk.device,
                    'value': disk.usage_percent
                })
            elif disk.usage_percent >= self.alert_thresholds['disk_warning']:
                alerts.append({
                    'type': 'disk_warning',
                    'severity': 'warning',
                    'message': f'Disco {disk.device} con poco espacio: {disk.usage_percent:.1f}%',
                    'device': disk.device,
                    'value': disk.usage_percent
                })
            
            # Alertas de temperatura
            if disk.temperature:
                if disk.temperature >= self.alert_thresholds['temperature_critical']:
                    alerts.append({
                        'type': 'temperature_critical',
                        'severity': 'critical',
                        'message': f'Temperatura crítica en {disk.device}: {disk.temperature}°C',
                        'device': disk.device,
                        'value': disk.temperature
                    })
                elif disk.temperature >= self.alert_thresholds['temperature_warning']:
                    alerts.append({
                        'type': 'temperature_warning',
                        'severity': 'warning',
                        'message': f'Temperatura alta en {disk.device}: {disk.temperature}°C',
                        'device': disk.device,
                        'value': disk.temperature
                    })
        
        return alerts
    
    def generate_report(self) -> Dict:
        """Generar reporte completo de salud"""
        system_health = self.get_system_health()
        disks = self.get_disk_health()
        network = self.get_network_stats()
        cameras = self.get_camera_status()
        alerts = self.check_alerts(system_health, disks) if system_health else []
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'system': asdict(system_health) if system_health else None,
            'disks': [asdict(d) for d in disks],
            'network': asdict(network) if network else None,
            'cameras': asdict(cameras) if cameras else None,
            'alerts': alerts,
            'status': 'critical' if any(a['severity'] == 'critical' for a in alerts) else 
                     'warning' if any(a['severity'] == 'warning' for a in alerts) else 'good'
        }
        
        return report
    
    def save_to_database(self, report: Dict):
        """Guardar reporte en base de datos"""
        try:
            # En producción, guardar en PostgreSQL
            # Por ahora, guardar en archivo JSON
            report_file = f"/var/log/cctv-system/health_{datetime.now().strftime('%Y%m%d')}.json"
            
            with open(report_file, 'a') as f:
                f.write(json.dumps(report) + '\n')
                
        except Exception as e:
            logger.error(f"Error guardando reporte: {e}")
    
    async def run(self):
        """Ejecutar monitoreo continuo"""
        self.running = True
        logger.info("Health Monitor iniciado")
        
        while self.running:
            try:
                # Generar reporte
                report = self.generate_report()
                
                # Guardar en base de datos
                self.save_to_database(report)
                
                # Log de alertas
                for alert in report['alerts']:
                    if alert['severity'] == 'critical':
                        logger.error(f"ALERTA CRÍTICA: {alert['message']}")
                    else:
                        logger.warning(f"ALERTA: {alert['message']}")
                
                # Esperar siguiente ciclo
                await asyncio.sleep(self.check_interval)
                
            except Exception as e:
                logger.error(f"Error en ciclo de monitoreo: {e}")
                await asyncio.sleep(5)
    
    def stop(self):
        """Detener monitoreo"""
        self.running = False
        logger.info("Health Monitor detenido")

# Instancia global
health_monitor = HealthMonitor()

# Función principal
async def main():
    try:
        await health_monitor.run()
    except KeyboardInterrupt:
        logger.info("Señal de interrupción recibida")
    finally:
        health_monitor.stop()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
