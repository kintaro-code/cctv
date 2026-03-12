import { useState, useEffect, useCallback } from 'react';
import { 
  Monitor, 
  Video, 
  AlertTriangle, 
  Search, 
  Map, 
  Settings, 
  Users, 
  HardDrive,
  Shield,
  LogOut,
  Mic,
  Bell,
  Maximize2,
  LayoutGrid,
  Play,
  Download,
  Camera,
  Volume2,
  VolumeX,
  FileVideo,
  Activity,
  Cpu,
  Lock,
  RefreshCw,
  Trash2,
  Edit,
  Plus,
  Check,
  ChevronDown,
  ChevronRight,
  Route,
  Fingerprint,
  Car,
  AlertOctagon,
  HelpCircle,
  MessageSquare,
  Zap,
  Scan,
  Moon,
  Sun,
  Languages,
  MicOff
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Switch } from '@/components/ui/switch';
import { Slider } from '@/components/ui/slider';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/components/ui/dropdown-menu';
import { toast } from 'sonner';
import { Toaster } from '@/components/ui/sonner';
import './App.css';

// Tipos
interface Camera {
  id: string;
  name: string;
  status: 'online' | 'offline' | 'error';
  stream_url?: string;
  location?: string;
  ai_enabled?: boolean;
}

interface Alert {
  id: string;
  camera_id: string;
  camera_name: string;
  alert_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  timestamp: string;
  acknowledged: boolean;
}

interface User {
  id: string;
  username: string;
  full_name: string;
  role: 'admin' | 'operator' | 'viewer';
  is_active: boolean;
}

interface Device {
  id: string;
  name: string;
  device_type: 'dvr' | 'nvr' | 'camera' | 'ipc';
  host: string;
  port: number;
  status: string;
  location?: string;
}

// Componente de Video Wall
function VideoWall({ 
  layout, 
  cameras, 
  selectedCameras,
  onCameraSelect,
  onCameraDoubleClick 
}: { 
  layout: { grid: [number, number] }; 
  cameras: Camera[];
  selectedCameras: string[];
  onCameraSelect: (id: string) => void;
  onCameraDoubleClick: (camera: Camera) => void;
}) {
  const [gridCells, setGridCells] = useState<number[]>([]);

  useEffect(() => {
    const totalCells = layout.grid[0] * layout.grid[1];
    setGridCells(Array.from({ length: totalCells }, (_, i) => i));
  }, [layout]);

  return (
    <div 
      className="grid gap-1 h-full w-full bg-black"
      style={{ 
        gridTemplateColumns: `repeat(${layout.grid[1]}, 1fr)`,
        gridTemplateRows: `repeat(${layout.grid[0]}, 1fr)`
      }}
    >
      {gridCells.map((cellIndex) => {
        const camera = cameras[cellIndex];
        const isSelected = camera && selectedCameras.includes(camera.id);

        return (
          <div
            key={cellIndex}
            className={`
              relative bg-gray-900 border border-gray-800 
              flex items-center justify-center overflow-hidden
              cursor-pointer transition-all duration-200
              ${isSelected ? 'ring-2 ring-blue-500' : ''}
              hover:border-gray-600
            `}
            onClick={() => camera && onCameraSelect(camera.id)}
            onDoubleClick={() => camera && onCameraDoubleClick(camera)}
          >
            {camera ? (
              <>
                {/* Simulación de video stream */}
                <div className="absolute inset-0 bg-gradient-to-br from-gray-800 to-gray-900">
                  <div className="absolute inset-0 flex items-center justify-center">
                    <Video className="w-12 h-12 text-gray-600" />
                  </div>
                  {/* Overlay de información */}
                  <div className="absolute top-2 left-2 right-2 flex justify-between items-start">
                    <div className="flex items-center gap-2">
                      <Badge variant={camera.status === 'online' ? 'default' : 'destructive'} className="text-xs">
                        {camera.status === 'online' ? '● LIVE' : '● OFF'}
                      </Badge>
                      <span className="text-xs text-white bg-black/50 px-2 py-0.5 rounded">
                        CAM-{String(cellIndex + 1).padStart(3, '0')}
                      </span>
                    </div>
                    {camera.ai_enabled && (
                      <Badge variant="secondary" className="text-xs bg-purple-500/20 text-purple-300">
                        <Scan className="w-3 h-3 mr-1" />
                        AI
                      </Badge>
                    )}
                  </div>
                  {/* Controles overlay */}
                  <div className="absolute bottom-2 left-2 right-2 flex justify-between items-center opacity-0 hover:opacity-100 transition-opacity">
                    <div className="flex gap-1">
                      <Button size="icon" variant="ghost" className="h-6 w-6 bg-black/50 hover:bg-black/70">
                        <Maximize2 className="w-3 h-3" />
                      </Button>
                      <Button size="icon" variant="ghost" className="h-6 w-6 bg-black/50 hover:bg-black/70">
                        <Camera className="w-3 h-3" />
                      </Button>
                    </div>
                    <span className="text-xs text-white bg-black/50 px-2 py-0.5 rounded">
                      {new Date().toLocaleTimeString()}
                    </span>
                  </div>
                </div>
                {/* Nombre de cámara */}
                <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-2">
                  <p className="text-xs text-white truncate">{camera.name}</p>
                </div>
              </>
            ) : (
              <div className="flex flex-col items-center gap-2 text-gray-600">
                <Video className="w-8 h-8" />
                <span className="text-xs">Sin señal</span>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

// Componente de Panel de Alertas
function AlertsPanel({ alerts, onAcknowledge }: { alerts: Alert[]; onAcknowledge: (id: string) => void }) {
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-500 text-white';
      case 'high': return 'bg-orange-500 text-white';
      case 'medium': return 'bg-yellow-500 text-black';
      default: return 'bg-blue-500 text-white';
    }
  };

  const getAlertIcon = (type: string) => {
    if (type.includes('face')) return <Fingerprint className="w-4 h-4" />;
    if (type.includes('plate') || type.includes('lpr')) return <Car className="w-4 h-4" />;
    if (type.includes('weapon')) return <AlertOctagon className="w-4 h-4" />;
    if (type.includes('motion')) return <Activity className="w-4 h-4" />;
    return <AlertTriangle className="w-4 h-4" />;
  };

  return (
    <ScrollArea className="h-[calc(100vh-200px)]">
      <div className="space-y-2 p-2">
        {alerts.map((alert) => (
          <Card 
            key={alert.id} 
            className={`
              cursor-pointer transition-all hover:shadow-md
              ${alert.acknowledged ? 'opacity-50' : ''}
              ${alert.severity === 'critical' ? 'border-red-500 border-2' : ''}
            `}
          >
            <CardContent className="p-3">
              <div className="flex items-start gap-3">
                <div className={`p-2 rounded-lg ${getSeverityColor(alert.severity)}`}>
                  {getAlertIcon(alert.alert_type)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <p className="font-medium text-sm truncate">{alert.message}</p>
                    <Badge className={`text-xs ${getSeverityColor(alert.severity)}`}>
                      {alert.severity}
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground mt-1">
                    {alert.camera_name} • {new Date(alert.timestamp).toLocaleString()}
                  </p>
                  <div className="flex items-center gap-2 mt-2">
                    <Button 
                      size="sm" 
                      variant="ghost" 
                      className="h-6 text-xs"
                      onClick={() => onAcknowledge(alert.id)}
                      disabled={alert.acknowledged}
                    >
                      <Check className="w-3 h-3 mr-1" />
                      {alert.acknowledged ? 'Reconocida' : 'Reconocer'}
                    </Button>
                    <Button size="sm" variant="ghost" className="h-6 text-xs">
                      <Video className="w-3 h-3 mr-1" />
                      Ver video
                    </Button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </ScrollArea>
  );
}

// Componente de Búsqueda Inteligente
function SmartSearch() {
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState<any[]>([]);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    
    setIsSearching(true);
    // Simular búsqueda con IA
    setTimeout(() => {
      setSearchResults([
        { type: 'video', title: 'Evento detectado - Cámara 1', time: '2024-03-12 14:30:15', confidence: 0.95 },
        { type: 'face', title: 'Rostro reconocido: Juan Pérez', time: '2024-03-12 14:25:30', confidence: 0.89 },
        { type: 'plate', title: 'Placa: ABC-1234', time: '2024-03-12 14:20:00', confidence: 0.92 },
      ]);
      setIsSearching(false);
      toast.success('Búsqueda completada', { description: `3 resultados encontrados para "${searchQuery}"` });
    }, 1500);
  };

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input
            placeholder="Describe lo que buscas: 'persona con camisa roja', 'vehículo azul', etc."
            className="pl-10"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
          />
        </div>
        <Button onClick={handleSearch} disabled={isSearching}>
          {isSearching ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
          Buscar
        </Button>
      </div>

      <div className="flex gap-2 flex-wrap">
        <Badge variant="outline" className="cursor-pointer hover:bg-secondary" onClick={() => setSearchQuery('persona caminando')}>
          <WalkIcon className="w-3 h-3 mr-1" />
          Personas
        </Badge>
        <Badge variant="outline" className="cursor-pointer hover:bg-secondary" onClick={() => setSearchQuery('vehículo')}>
          <Car className="w-3 h-3 mr-1" />
          Vehículos
        </Badge>
        <Badge variant="outline" className="cursor-pointer hover:bg-secondary" onClick={() => setSearchQuery('cara')}>
          <Fingerprint className="w-3 h-3 mr-1" />
          Rostros
        </Badge>
        <Badge variant="outline" className="cursor-pointer hover:bg-secondary" onClick={() => setSearchQuery('movimiento rápido')}>
          <Zap className="w-3 h-3 mr-1" />
          Movimiento rápido
        </Badge>
      </div>

      {searchResults.length > 0 && (
        <div className="space-y-2">
          <h4 className="font-medium">Resultados de búsqueda</h4>
          {searchResults.map((result, idx) => (
            <Card key={idx} className="cursor-pointer hover:bg-secondary/50 transition-colors">
              <CardContent className="p-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    {result.type === 'video' && <Video className="w-5 h-5 text-blue-500" />}
                    {result.type === 'face' && <Fingerprint className="w-5 h-5 text-purple-500" />}
                    {result.type === 'plate' && <Car className="w-5 h-5 text-green-500" />}
                    <div>
                      <p className="font-medium text-sm">{result.title}</p>
                      <p className="text-xs text-muted-foreground">{result.time}</p>
                    </div>
                  </div>
                  <Badge variant="secondary">{(result.confidence * 100).toFixed(0)}% match</Badge>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

// Icono de caminar
function WalkIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M13 4v2.5" />
      <path d="M16 20h4" />
      <path d="M19 16l-2.5-5L14 8" />
      <path d="M8 20l-2-3" />
      <path d="M5 16l2.5-5L10 8" />
      <circle cx="12" cy="4" r="2" />
    </svg>
  );
}

// Componente de Mapa de Trazabilidad
function RouteMap() {
  const [selectedPlate, setSelectedPlate] = useState('');
  const [routePoints, setRoutePoints] = useState<any[]>([]);

  const searchRoute = () => {
    // Simular puntos de ruta
    setRoutePoints([
      { camera: 'Entrada Principal', time: '14:00:00', lat: 19.4326, lng: -99.1332 },
      { camera: 'Pasillo A', time: '14:05:23', lat: 19.4330, lng: -99.1335 },
      { camera: 'Estacionamiento', time: '14:10:45', lat: 19.4335, lng: -99.1340 },
      { camera: 'Salida Norte', time: '14:15:12', lat: 19.4340, lng: -99.1345 },
    ]);
    toast.success('Ruta trazada', { description: `4 puntos encontrados para placa ${selectedPlate}` });
  };

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        <Input
          placeholder="Ingrese número de placa"
          value={selectedPlate}
          onChange={(e) => setSelectedPlate(e.target.value.toUpperCase())}
        />
        <Button onClick={searchRoute}>
          <Route className="w-4 h-4 mr-2" />
          Trazar ruta
        </Button>
      </div>

      {/* Mapa simulado */}
      <div className="aspect-video bg-gray-900 rounded-lg relative overflow-hidden">
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center text-gray-500">
            <Map className="w-16 h-16 mx-auto mb-2" />
            <p>Mapa de trazabilidad</p>
            <p className="text-sm">Integración con Google Maps / OpenStreetMap</p>
          </div>
        </div>
        
        {/* Puntos de ruta simulados */}
        {routePoints.length > 0 && (
          <div className="absolute inset-0 p-4">
            <svg className="w-full h-full">
              {routePoints.map((_, idx) => (
                <g key={idx}>
                  <circle
                    cx={`${20 + idx * 20}%`}
                    cy={`${30 + (idx % 2) * 40}%`}
                    r="8"
                    className="fill-blue-500 stroke-white stroke-2"
                  />
                  {idx > 0 && (
                    <line
                      x1={`${20 + (idx - 1) * 20}%`}
                      y1={`${30 + ((idx - 1) % 2) * 40}%`}
                      x2={`${20 + idx * 20}%`}
                      y2={`${30 + (idx % 2) * 40}%`}
                      className="stroke-blue-500 stroke-2"
                    />
                  )}
                </g>
              ))}
            </svg>
          </div>
        )}
      </div>

      {routePoints.length > 0 && (
        <div className="space-y-2">
          <h4 className="font-medium">Puntos de detección</h4>
          <div className="space-y-2">
            {routePoints.map((point, idx) => (
              <div key={idx} className="flex items-center gap-3 p-2 bg-secondary rounded-lg">
                <div className="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center text-white text-sm font-bold">
                  {idx + 1}
                </div>
                <div className="flex-1">
                  <p className="font-medium text-sm">{point.camera}</p>
                  <p className="text-xs text-muted-foreground">{point.time}</p>
                </div>
                <Button size="sm" variant="ghost">
                  <Video className="w-4 h-4" />
                </Button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// Componente de Control de Alarmas
function AlarmControl() {
  const [sirens, setSirens] = useState([
    { id: '1', name: 'Sirena Principal', status: 'off', zone: 'Edificio A' },
    { id: '2', name: 'Sirena Estacionamiento', status: 'off', zone: 'Parking' },
    { id: '3', name: 'Sirena Perimetral', status: 'off', zone: 'Exterior' },
  ]);

  const toggleSiren = (id: string) => {
    setSirens(sirens.map(s => 
      s.id === id ? { ...s, status: s.status === 'off' ? 'on' : 'off' } : s
    ));
    const siren = sirens.find(s => s.id === id);
    toast.info(`Sirena ${siren?.name}`, { 
      description: siren?.status === 'off' ? 'Activada' : 'Desactivada' 
    });
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {sirens.map((siren) => (
          <Card key={siren.id} className={siren.status === 'on' ? 'border-red-500 border-2' : ''}>
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">{siren.name}</p>
                  <p className="text-sm text-muted-foreground">{siren.zone}</p>
                </div>
                <div className={`w-3 h-3 rounded-full ${siren.status === 'on' ? 'bg-red-500 animate-pulse' : 'bg-gray-400'}`} />
              </div>
              <Button 
                className="w-full mt-4" 
                variant={siren.status === 'on' ? 'destructive' : 'default'}
                onClick={() => toggleSiren(siren.id)}
              >
                {siren.status === 'on' ? (
                  <><VolumeX className="w-4 h-4 mr-2" /> Apagar</>
                ) : (
                  <><Volume2 className="w-4 h-4 mr-2" /> Activar</>
                )}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Configuración de Alarmas</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Activar en detección de arma</Label>
            <Switch defaultChecked />
          </div>
          <div className="flex items-center justify-between">
            <Label>Activar en intrusión</Label>
            <Switch defaultChecked />
          </div>
          <div className="flex items-center justify-between">
            <Label>Activar en placa prohibida</Label>
            <Switch />
          </div>
          <div className="space-y-2">
            <Label>Tiempo de activación (segundos)</Label>
            <Slider defaultValue={[30]} max={120} step={5} />
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

// Componente de Gestión de Dispositivos
function DeviceManagement() {
  const [devices, setDevices] = useState<Device[]>([
    { id: '1', name: 'DVR Principal', device_type: 'dvr', host: '192.168.1.100', port: 554, status: 'online', location: 'Sala de Servidores' },
    { id: '2', name: 'NVR Oficinas', device_type: 'nvr', host: '192.168.1.101', port: 554, status: 'online', location: 'Oficina Principal' },
    { id: '3', name: 'Cámara IP Entrada', device_type: 'ipc', host: '192.168.1.150', port: 80, status: 'offline', location: 'Entrada Principal' },
  ]);

  const [showAddDialog, setShowAddDialog] = useState(false);
  const [newDevice, setNewDevice] = useState<Partial<Device>>({});

  const addDevice = () => {
    if (newDevice.name && newDevice.host) {
      setDevices([...devices, { 
        ...newDevice, 
        id: Date.now().toString(),
        status: 'offline'
      } as Device]);
      setShowAddDialog(false);
      setNewDevice({});
      toast.success('Dispositivo agregado');
    }
  };

  const removeDevice = (id: string) => {
    setDevices(devices.filter(d => d.id !== id));
    toast.success('Dispositivo eliminado');
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h3 className="font-medium">Dispositivos ({devices.length})</h3>
        <Dialog open={showAddDialog} onOpenChange={setShowAddDialog}>
          <DialogTrigger asChild>
            <Button><Plus className="w-4 h-4 mr-2" /> Agregar</Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Agregar Dispositivo</DialogTitle>
            </DialogHeader>
            <div className="space-y-4">
              <div>
                <Label>Nombre</Label>
                <Input 
                  value={newDevice.name || ''} 
                  onChange={(e) => setNewDevice({...newDevice, name: e.target.value})}
                />
              </div>
              <div>
                <Label>Tipo</Label>
                <Select 
                  value={newDevice.device_type} 
                  onValueChange={(v) => setNewDevice({...newDevice, device_type: v as any})}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="dvr">DVR</SelectItem>
                    <SelectItem value="nvr">NVR</SelectItem>
                    <SelectItem value="camera">Cámara</SelectItem>
                    <SelectItem value="ipc">Cámara IP</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label>Dirección IP</Label>
                <Input 
                  value={newDevice.host || ''} 
                  onChange={(e) => setNewDevice({...newDevice, host: e.target.value})}
                />
              </div>
              <div>
                <Label>Puerto</Label>
                <Input 
                  type="number"
                  value={newDevice.port || ''} 
                  onChange={(e) => setNewDevice({...newDevice, port: parseInt(e.target.value)})}
                />
              </div>
              <div>
                <Label>Ubicación</Label>
                <Input 
                  value={newDevice.location || ''} 
                  onChange={(e) => setNewDevice({...newDevice, location: e.target.value})}
                />
              </div>
              <Button onClick={addDevice} className="w-full">Guardar</Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Nombre</TableHead>
            <TableHead>Tipo</TableHead>
            <TableHead>IP:Puerto</TableHead>
            <TableHead>Ubicación</TableHead>
            <TableHead>Estado</TableHead>
            <TableHead>Acciones</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {devices.map((device) => (
            <TableRow key={device.id}>
              <TableCell className="font-medium">{device.name}</TableCell>
              <TableCell>
                <Badge variant="outline">
                  {device.device_type.toUpperCase()}
                </Badge>
              </TableCell>
              <TableCell>{device.host}:{device.port}</TableCell>
              <TableCell>{device.location}</TableCell>
              <TableCell>
                <Badge className={device.status === 'online' ? 'bg-green-500' : 'bg-red-500'}>
                  {device.status}
                </Badge>
              </TableCell>
              <TableCell>
                <div className="flex gap-1">
                  <Button size="icon" variant="ghost" className="h-8 w-8">
                    <Edit className="w-4 h-4" />
                  </Button>
                  <Button size="icon" variant="ghost" className="h-8 w-8" onClick={() => removeDevice(device.id)}>
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </div>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}

// Componente de Configuración del Sistema
function SystemSettings() {
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="text-sm flex items-center gap-2">
            <HardDrive className="w-4 h-4" />
            Almacenamiento
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>Disco Principal</span>
              <span>75% usado (750GB / 1TB)</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div className="bg-blue-500 h-2 rounded-full" style={{ width: '75%' }} />
            </div>
          </div>
          <div className="flex items-center justify-between">
            <Label>Retención de grabaciones (días)</Label>
            <Input type="number" defaultValue={30} className="w-20" />
          </div>
          <div className="flex items-center justify-between">
            <Label>Compresión de video</Label>
            <Select defaultValue="h264">
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="h264">H.264</SelectItem>
                <SelectItem value="h265">H.265</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm flex items-center gap-2">
            <Cpu className="w-4 h-4" />
            Inteligencia Artificial
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Reconocimiento facial</Label>
            <Switch defaultChecked />
          </div>
          <div className="flex items-center justify-between">
            <Label>Reconocimiento de placas (LPR)</Label>
            <Switch defaultChecked />
          </div>
          <div className="flex items-center justify-between">
            <Label>Detección de armas</Label>
            <Switch />
          </div>
          <div className="flex items-center justify-between">
            <Label>Análisis de comportamiento</Label>
            <Switch />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm flex items-center gap-2">
            <Bell className="w-4 h-4" />
            Notificaciones
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Notificaciones por email</Label>
            <Switch defaultChecked />
          </div>
          <div className="flex items-center justify-between">
            <Label>Notificaciones push móvil</Label>
            <Switch defaultChecked />
          </div>
          <div>
            <Label>Email de notificaciones</Label>
            <Input type="email" placeholder="admin@ejemplo.com" />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm flex items-center gap-2">
            <Shield className="w-4 h-4" />
            Seguridad
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Autenticación de dos factores</Label>
            <Switch />
          </div>
          <div className="flex items-center justify-between">
            <Label>Bloqueo por intentos fallidos</Label>
            <Switch defaultChecked />
          </div>
          <div>
            <Label>Tiempo de sesión (minutos)</Label>
            <Slider defaultValue={[30]} max={120} step={5} />
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

// Componente de Agente de IA con Voz
function AIAgentPanel() {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [messages, setMessages] = useState<{type: 'user' | 'agent', text: string}[]>([]);
  const [language, setLanguage] = useState('es');

  const startListening = () => {
    setIsListening(true);
    setTranscript('Escuchando...');
    
    // Simular reconocimiento de voz
    setTimeout(() => {
      const demoCommands = [
        'Mostrar cámaras del edificio A',
        'Buscar persona con camisa roja',
        'Activar sirena principal',
        'Crear respaldo del sistema'
      ];
      const randomCommand = demoCommands[Math.floor(Math.random() * demoCommands.length)];
      setTranscript(randomCommand);
      setMessages(prev => [...prev, { type: 'user', text: randomCommand }]);
      
      // Respuesta del agente
      setTimeout(() => {
        const responses: Record<string, string> = {
          'es': 'Entendido. Procesando tu solicitud...',
          'en': 'Understood. Processing your request...',
          'pt': 'Entendido. Processando sua solicitação...'
        };
        setMessages(prev => [...prev, { type: 'agent', text: responses[language] }]);
        toast.success('Comando procesado');
        setIsListening(false);
      }, 1000);
    }, 2000);
  };

  const stopListening = () => {
    setIsListening(false);
    setTranscript('');
  };

  const sendTextCommand = (text: string) => {
    if (!text.trim()) return;
    setMessages(prev => [...prev, { type: 'user', text }]);
    
    setTimeout(() => {
      setMessages(prev => [...prev, { 
        type: 'agent', 
        text: 'He recibido tu mensaje. ¿En qué más puedo ayudarte?' 
      }]);
    }, 500);
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header del agente */}
      <div className="flex items-center justify-between p-4 border-b">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
            <MessageSquare className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="font-medium">Asistente CCTV AI</h3>
            <p className="text-xs text-muted-foreground">Activa con "Asistente" o "CCTV"</p>
          </div>
        </div>
        <Select value={language} onValueChange={setLanguage}>
          <SelectTrigger className="w-32">
            <Languages className="w-4 h-4 mr-2" />
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="es">Español</SelectItem>
            <SelectItem value="en">English</SelectItem>
            <SelectItem value="pt">Português</SelectItem>
            <SelectItem value="fr">Français</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Área de mensajes */}
      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-muted-foreground py-8">
              <MessageSquare className="w-12 h-12 mx-auto mb-2 opacity-50" />
              <p>Di "Asistente" para activarme</p>
              <p className="text-sm">o escribe tu consulta</p>
            </div>
          )}
          {messages.map((msg, idx) => (
            <div 
              key={idx} 
              className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div 
                className={`max-w-[80%] rounded-lg p-3 ${
                  msg.type === 'user' 
                    ? 'bg-blue-500 text-white' 
                    : 'bg-secondary'
                }`}
              >
                <p className="text-sm">{msg.text}</p>
              </div>
            </div>
          ))}
        </div>
      </ScrollArea>

      {/* Área de entrada */}
      <div className="p-4 border-t space-y-2">
        {transcript && (
          <div className="text-sm text-muted-foreground bg-secondary p-2 rounded">
            {transcript}
          </div>
        )}
        <div className="flex gap-2">
          <Button
            variant={isListening ? 'destructive' : 'default'}
            size="icon"
            onClick={isListening ? stopListening : startListening}
            className={isListening ? 'animate-pulse' : ''}
          >
            {isListening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
          </Button>
          <Input 
            placeholder="Escribe un comando..."
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                sendTextCommand((e.target as HTMLInputElement).value);
                (e.target as HTMLInputElement).value = '';
              }
            }}
          />
          <Button variant="ghost" size="icon">
            <HelpCircle className="w-4 h-4" />
          </Button>
        </div>
        
        {/* Comandos sugeridos */}
        <div className="flex gap-2 flex-wrap">
          <Badge 
            variant="outline" 
            className="cursor-pointer hover:bg-secondary text-xs"
            onClick={() => sendTextCommand('Mostrar cámaras')}
          >
            Mostrar cámaras
          </Badge>
          <Badge 
            variant="outline" 
            className="cursor-pointer hover:bg-secondary text-xs"
            onClick={() => sendTextCommand('Ver alertas')}
          >
            Ver alertas
          </Badge>
          <Badge 
            variant="outline" 
            className="cursor-pointer hover:bg-secondary text-xs"
            onClick={() => sendTextCommand('Crear tutorial')}
          >
            Crear tutorial
          </Badge>
        </div>
      </div>
    </div>
  );
}

// Componente principal de la aplicación
function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [activeTab, setActiveTab] = useState('videowall');
  const [videoLayout, setVideoLayout] = useState({ grid: [2, 2] as [number, number] });
  const [selectedCameras, setSelectedCameras] = useState<string[]>([]);
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [showAIAgent, setShowAIAgent] = useState(false);

  // Datos de ejemplo
  const [cameras] = useState<Camera[]>(
    Array.from({ length: 16 }, (_, i) => ({
      id: `cam-${i + 1}`,
      name: `Cámara ${i + 1} - ${['Entrada', 'Pasillo', 'Estacionamiento', 'Oficina'][i % 4]}`,
      status: Math.random() > 0.2 ? 'online' : 'offline',
      ai_enabled: i < 8,
    }))
  );

  const [alerts, setAlerts] = useState<Alert[]>([
    { 
      id: '1', 
      camera_id: 'cam-1', 
      camera_name: 'Cámara 1 - Entrada',
      alert_type: 'motion', 
      severity: 'medium', 
      message: 'Movimiento detectado en zona restringida',
      timestamp: new Date().toISOString(),
      acknowledged: false 
    },
    { 
      id: '2', 
      camera_id: 'cam-3', 
      camera_name: 'Cámara 3 - Estacionamiento',
      alert_type: 'face', 
      severity: 'high', 
      message: 'Rostro reconocido: Persona en lista de vigilancia',
      timestamp: new Date(Date.now() - 300000).toISOString(),
      acknowledged: false 
    },
    { 
      id: '3', 
      camera_id: 'cam-5', 
      camera_name: 'Cámara 5 - Entrada',
      alert_type: 'plate', 
      severity: 'low', 
      message: 'Placa detectada: ABC-1234',
      timestamp: new Date(Date.now() - 600000).toISOString(),
      acknowledged: true 
    },
  ]);

  const [users] = useState<User[]>([
    { id: '1', username: 'admin', full_name: 'Administrador', role: 'admin', is_active: true },
    { id: '2', username: 'operador1', full_name: 'Juan Pérez', role: 'operator', is_active: true },
    { id: '3', username: 'visor1', full_name: 'María García', role: 'viewer', is_active: true },
  ]);

  const layouts = [
    { id: '1x1', name: '1x1', grid: [1, 1] },
    { id: '2x2', name: '2x2', grid: [2, 2] },
    { id: '3x3', name: '3x3', grid: [3, 3] },
    { id: '4x4', name: '4x4', grid: [4, 4] },
    { id: '6x6', name: '6x6', grid: [6, 6] },
    { id: '8x8', name: '8x8', grid: [8, 8] },
    { id: '11x12', name: '11x12 (128)', grid: [11, 12] },
  ];

  const handleCameraSelect = useCallback((cameraId: string) => {
    setSelectedCameras(prev => 
      prev.includes(cameraId) 
        ? prev.filter(id => id !== cameraId)
        : [...prev, cameraId]
    );
  }, []);

  const handleAcknowledgeAlert = useCallback((alertId: string) => {
    setAlerts(prev => prev.map(a => 
      a.id === alertId ? { ...a, acknowledged: true } : a
    ));
    toast.success('Alerta reconocida');
  }, []);

  const unacknowledgedAlerts = alerts.filter(a => !a.acknowledged);

  return (
    <div className={`min-h-screen ${isDarkMode ? 'dark' : ''}`}>
      <Toaster position="top-right" />
      
      <div className="flex h-screen bg-background">
        {/* Sidebar */}
        <aside 
          className={`
            ${sidebarOpen ? 'w-64' : 'w-16'} 
            bg-card border-r transition-all duration-300 flex flex-col
          `}
        >
          {/* Logo */}
          <div className="h-16 flex items-center justify-center border-b px-4">
            {sidebarOpen ? (
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                  <Shield className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h1 className="font-bold text-sm leading-tight">CCTV Command</h1>
                  <p className="text-xs text-muted-foreground">Center Pro</p>
                </div>
              </div>
            ) : (
              <Shield className="w-6 h-6 text-blue-500" />
            )}
          </div>

          {/* Navigation */}
          <ScrollArea className="flex-1 py-4">
            <nav className="space-y-1 px-2">
              <Button
                variant={activeTab === 'videowall' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('videowall')}
              >
                <Monitor className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Video Wall</span>}
              </Button>
              
              <Button
                variant={activeTab === 'alerts' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('alerts')}
              >
                <div className="relative">
                  <AlertTriangle className="w-5 h-5" />
                  {unacknowledgedAlerts.length > 0 && (
                    <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full text-xs text-white flex items-center justify-center">
                      {unacknowledgedAlerts.length}
                    </span>
                  )}
                </div>
                {sidebarOpen && <span className="ml-2">Alertas</span>}
              </Button>
              
              <Button
                variant={activeTab === 'search' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('search')}
              >
                <Search className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Búsqueda IA</span>}
              </Button>
              
              <Button
                variant={activeTab === 'map' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('map')}
              >
                <Map className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Trazabilidad</span>}
              </Button>
              
              <Button
                variant={activeTab === 'alarms' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('alarms')}
              >
                <Bell className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Alarmas</span>}
              </Button>
              
              <Button
                variant={activeTab === 'devices' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('devices')}
              >
                <Video className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Dispositivos</span>}
              </Button>
              
              <Button
                variant={activeTab === 'recordings' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('recordings')}
              >
                <FileVideo className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Grabaciones</span>}
              </Button>
              
              <Separator className="my-2" />
              
              <Button
                variant={activeTab === 'users' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('users')}
              >
                <Users className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Usuarios</span>}
              </Button>
              
              <Button
                variant={activeTab === 'settings' ? 'secondary' : 'ghost'}
                className={`w-full justify-start ${!sidebarOpen && 'justify-center px-2'}`}
                onClick={() => setActiveTab('settings')}
              >
                <Settings className="w-5 h-5" />
                {sidebarOpen && <span className="ml-2">Configuración</span>}
              </Button>
            </nav>
          </ScrollArea>

          {/* Footer */}
          <div className="border-t p-2">
            <Button
              variant="ghost"
              size="icon"
              className="w-full"
              onClick={() => setSidebarOpen(!sidebarOpen)}
            >
              {sidebarOpen ? <ChevronDown className="w-5 h-5 rotate-90" /> : <ChevronRight className="w-5 h-5" />}
            </Button>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 flex flex-col overflow-hidden">
          {/* Header */}
          <header className="h-16 border-b bg-card flex items-center justify-between px-4">
            <div className="flex items-center gap-4">
              <h2 className="font-semibold capitalize">
                {activeTab.replace('-', ' ')}
              </h2>
              
              {activeTab === 'videowall' && (
                <div className="flex items-center gap-2">
                  <Select 
                    value={`${videoLayout.grid[0]}x${videoLayout.grid[1]}`}
                    onValueChange={(value) => {
                      const layout = layouts.find(l => l.id === value);
                      if (layout) setVideoLayout({ grid: layout.grid as [number, number] });
                    }}
                  >
                    <SelectTrigger className="w-32 h-8">
                      <LayoutGrid className="w-4 h-4 mr-2" />
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {layouts.map(l => (
                        <SelectItem key={l.id} value={l.id}>{l.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  
                  <span className="text-sm text-muted-foreground">
                    {selectedCameras.length} seleccionadas
                  </span>
                </div>
              )}
            </div>

            <div className="flex items-center gap-2">
              {/* Botón de Agente IA */}
              <Button
                variant="outline"
                size="sm"
                onClick={() => setShowAIAgent(!showAIAgent)}
                className={showAIAgent ? 'bg-blue-500/20 text-blue-500' : ''}
              >
                <MessageSquare className="w-4 h-4 mr-2" />
                Asistente IA
              </Button>

              <Button
                variant="ghost"
                size="icon"
                onClick={() => setIsDarkMode(!isDarkMode)}
              >
                {isDarkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
              </Button>

              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-sm font-bold">
                      A
                    </div>
                    <span className="hidden md:inline">Admin</span>
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  <DropdownMenuItem>Perfil</DropdownMenuItem>
                  <DropdownMenuItem>Preferencias</DropdownMenuItem>
                  <DropdownMenuItem className="text-red-500">
                    <LogOut className="w-4 h-4 mr-2" />
                    Cerrar sesión
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          </header>

          {/* Content Area */}
          <div className="flex-1 flex overflow-hidden">
            <div className={`flex-1 overflow-auto p-4 ${showAIAgent ? 'mr-80' : ''}`}>
              {activeTab === 'videowall' && (
                <VideoWall 
                  layout={videoLayout}
                  cameras={cameras}
                  selectedCameras={selectedCameras}
                  onCameraSelect={handleCameraSelect}
                  onCameraDoubleClick={(cam) => toast.info(`Cámara: ${cam.name}`)}
                />
              )}

              {activeTab === 'alerts' && (
                <div className="max-w-4xl mx-auto">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-medium">Alertas del Sistema</h3>
                    <div className="flex gap-2">
                      <Badge variant="outline" className="bg-red-500/10 text-red-500">
                        {unacknowledgedAlerts.filter(a => a.severity === 'critical').length} Críticas
                      </Badge>
                      <Badge variant="outline" className="bg-orange-500/10 text-orange-500">
                        {unacknowledgedAlerts.filter(a => a.severity === 'high').length} Altas
                      </Badge>
                    </div>
                  </div>
                  <AlertsPanel alerts={alerts} onAcknowledge={handleAcknowledgeAlert} />
                </div>
              )}

              {activeTab === 'search' && (
                <div className="max-w-4xl mx-auto">
                  <SmartSearch />
                </div>
              )}

              {activeTab === 'map' && (
                <div className="max-w-4xl mx-auto">
                  <RouteMap />
                </div>
              )}

              {activeTab === 'alarms' && (
                <div className="max-w-4xl mx-auto">
                  <AlarmControl />
                </div>
              )}

              {activeTab === 'devices' && (
                <div className="max-w-6xl mx-auto">
                  <DeviceManagement />
                </div>
              )}

              {activeTab === 'recordings' && (
                <div className="max-w-6xl mx-auto space-y-4">
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-sm">Búsqueda de Grabaciones</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex gap-4">
                        <div className="flex-1">
                          <Label className="text-xs">Fecha inicio</Label>
                          <Input type="datetime-local" />
                        </div>
                        <div className="flex-1">
                          <Label className="text-xs">Fecha fin</Label>
                          <Input type="datetime-local" />
                        </div>
                        <div className="flex-1">
                          <Label className="text-xs">Cámaras</Label>
                          <Select>
                            <SelectTrigger>
                              <SelectValue placeholder="Todas" />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="all">Todas las cámaras</SelectItem>
                              {cameras.map(c => (
                                <SelectItem key={c.id} value={c.id}>{c.name}</SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="flex items-end">
                          <Button>
                            <Search className="w-4 h-4 mr-2" />
                            Buscar
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {Array.from({ length: 6 }).map((_, i) => (
                      <Card key={i} className="cursor-pointer hover:shadow-lg transition-shadow">
                        <CardContent className="p-0">
                          <div className="aspect-video bg-gray-800 flex items-center justify-center">
                            <Play className="w-12 h-12 text-white/50" />
                          </div>
                          <div className="p-3">
                            <p className="font-medium text-sm">Grabación {i + 1}</p>
                            <p className="text-xs text-muted-foreground">
                              Cámara {(i % 4) + 1} • {new Date(Date.now() - i * 3600000).toLocaleString()}
                            </p>
                            <div className="flex gap-2 mt-2">
                              <Button size="sm" variant="ghost" className="h-7">
                                <Play className="w-3 h-3 mr-1" />
                                Reproducir
                              </Button>
                              <Button size="sm" variant="ghost" className="h-7">
                                <Download className="w-3 h-3 mr-1" />
                                Descargar
                              </Button>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'users' && (
                <div className="max-w-4xl mx-auto">
                  <div className="flex justify-between items-center mb-4">
                    <h3 className="font-medium">Usuarios del Sistema</h3>
                    <Button><Plus className="w-4 h-4 mr-2" /> Agregar Usuario</Button>
                  </div>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Usuario</TableHead>
                        <TableHead>Nombre</TableHead>
                        <TableHead>Rol</TableHead>
                        <TableHead>Estado</TableHead>
                        <TableHead>Acciones</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {users.map((user) => (
                        <TableRow key={user.id}>
                          <TableCell className="font-medium">{user.username}</TableCell>
                          <TableCell>{user.full_name}</TableCell>
                          <TableCell>
                            <Badge variant={user.role === 'admin' ? 'default' : 'secondary'}>
                              {user.role}
                            </Badge>
                          </TableCell>
                          <TableCell>
                            <Badge className={user.is_active ? 'bg-green-500' : 'bg-gray-500'}>
                              {user.is_active ? 'Activo' : 'Inactivo'}
                            </Badge>
                          </TableCell>
                          <TableCell>
                            <div className="flex gap-1">
                              <Button size="icon" variant="ghost" className="h-8 w-8">
                                <Edit className="w-4 h-4" />
                              </Button>
                              <Button size="icon" variant="ghost" className="h-8 w-8">
                                <Lock className="w-4 h-4" />
                              </Button>
                            </div>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              )}

              {activeTab === 'settings' && (
                <div className="max-w-2xl mx-auto">
                  <SystemSettings />
                </div>
              )}
            </div>

            {/* Panel del Agente de IA */}
            {showAIAgent && (
              <div className="w-80 border-l bg-card">
                <AIAgentPanel />
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
