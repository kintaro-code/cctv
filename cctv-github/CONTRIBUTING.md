# 🤝 Guía de Contribución

¡Gracias por tu interés en contribuir a CCTV Command Center Pro! Este documento proporciona las pautas para contribuir al proyecto.

## 📋 Código de Conducta

Este proyecto y todos los participantes están gobernados por nuestro [Código de Conducta](CODE_OF_CONDUCT.md). Al participar, se espera que cumplas con este código.

## 🚀 Cómo Contribuir

### Reportar Bugs

Si encuentras un bug, por favor crea un issue en GitHub con la siguiente información:

- **Título claro y descriptivo**
- **Descripción detallada** del problema
- **Pasos para reproducir** el comportamiento
- **Comportamiento esperado** vs **comportamiento actual**
- **Screenshots** si aplica
- **Información del sistema:**
  - Versión de CCTV Command Center Pro
  - Sistema operativo y versión
  - Navegador y versión
  - Logs relevantes

### Sugerir Mejoras

Las sugerencias de mejoras son bienvenidas. Por favor crea un issue con:

- **Descripción clara** de la mejora
- **Problema que resuelve** o **valor que añade**
- **Posible implementación** (opcional)
- **Ejemplos de uso**

### Pull Requests

1. **Fork** el repositorio
2. **Crea una rama** para tu feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. **Push** a la rama (`git push origin feature/AmazingFeature`)
5. **Abre un Pull Request**

#### Estándares de Código

**Python (Backend):**
- Seguir [PEP 8](https://pep8.org/)
- Usar type hints
- Documentar funciones con docstrings
- Cobertura de tests > 80%

```python
def process_frame(frame: np.ndarray, camera_id: str) -> Dict[str, Any]:
    """
    Procesa un frame de video.
    
    Args:
        frame: Array numpy con la imagen
        camera_id: Identificador de la cámara
        
    Returns:
        Diccionario con resultados del procesamiento
    """
    pass
```

**TypeScript/React (Frontend):**
- Usar componentes funcionales
- Tipado estricto
- Nomenclatura: PascalCase para componentes, camelCase para funciones

```typescript
interface CameraProps {
  id: string;
  name: string;
  status: 'online' | 'offline';
}

const CameraCard: React.FC<CameraProps> = ({ id, name, status }) => {
  return (
    <div className={`camera-card ${status}`}>
      <h3>{name}</h3>
    </div>
  );
};
```

### Commits

Usa [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` Nueva funcionalidad
- `fix:` Corrección de bug
- `docs:` Cambios en documentación
- `style:` Cambios de formato
- `refactor:` Refactorización de código
- `test:` Cambios en tests
- `chore:` Tareas de mantenimiento

Ejemplos:
```
feat: add facial recognition to video processor
fix: resolve memory leak in stream handler
docs: update API documentation for cameras endpoint
```

## 🏗️ Estructura del Proyecto

```
cctv-command-center/
├── backend/           # API FastAPI
│   ├── api/          # Endpoints
│   ├── core/         # Configuración
│   ├── models/       # Modelos SQLAlchemy
│   └── services/     # Lógica de negocio
├── frontend/         # React + TypeScript
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── hooks/
├── ai-agent/         # Agente de IA
│   ├── voice/        # Procesamiento de voz
│   └── vision/       # Procesamiento de visión
├── docker/           # Configuración Docker
├── docs/             # Documentación
└── tests/            # Tests
```

## 🧪 Testing

### Backend

```bash
cd backend
python -m pytest --cov=app --cov-report=html
```

### Frontend

```bash
cd frontend
npm test
npm run test:coverage
```

### E2E

```bash
cd tests/e2e
npm run cypress:open
```

## 📚 Documentación

- Actualiza la documentación cuando agregues/Modifiques funcionalidades
- Usa ejemplos de código
- Mantén el README.md actualizado

## 🏷️ Versionado

Seguimos [Semantic Versioning](https://semver.org/):

- `MAJOR`: Cambios incompatibles
- `MINOR`: Nuevas funcionalidades (compatibles)
- `PATCH`: Correcciones de bugs

## 📝 Checklist de Pull Request

- [ ] Código sigue los estándares del proyecto
- [ ] Tests pasan localmente
- [ ] Documentación actualizada
- [ ] CHANGELOG.md actualizado
- [ ] Commits siguen Conventional Commits
- [ ] No hay conflictos con la rama principal

## 💬 Comunicación

- **GitHub Issues**: Bugs y features
- **GitHub Discussions**: Preguntas y discusiones
- **Discord**: Chat en tiempo real
- **Email**: contacto@cctv-command.center

## 🎯 Áreas de Contribución

### Alta Prioridad
- [ ] Soporte para más protocolos de cámaras
- [ ] Mejoras en reconocimiento facial
- [ ] Optimización de rendimiento
- [ ] Tests de cobertura

### Media Prioridad
- [ ] Nuevos widgets de dashboard
- [ ] Mejoras en la UI/UX
- [ ] Documentación en más idiomas
- [ ] Integraciones con otros sistemas

### Baja Prioridad
- [ ] Temas personalizables
- [ ] Plugins y extensiones
- [ ] Temas oscuros/claros adicionales

## 🏆 Reconocimiento

Los contribuyentes serán reconocidos en:

- Archivo `CONTRIBUTORS.md`
- Sección de agradecimientos en releases
- Página web del proyecto

## ❓ Preguntas Frecuentes

**¿Puedo contribuir sin saber programar?**
¡Sí! Puedes ayudar con:
- Documentación
- Traducciones
- Reportar bugs
- Diseño UI/UX
- Testing

**¿Cuánto tiempo toma revisar un PR?**
Generalmente 3-7 días hábiles.

**¿Puedo trabajar en un issue asignado a alguien más?**
Comenta en el issue primero para coordinar.

## 📄 Licencia

Al contribuir, aceptas que tus contribuciones serán licenciadas bajo la [Licencia MIT](LICENSE).

---

¡Gracias por contribuir a hacer CCTV Command Center Pro mejor! 🎉
