# LocalVibe - App de Negocios Cercanos

## Problema Original
Crear una app donde se muestren los negocios cercanos a la ubicación del usuario, con:
- Espacio publicitario con banner en carrusel
- Filtrado por tipo de negocio (cafetería, restaurantes, hoteles, transporte)
- Restaurantes seleccionados por default
- Cards con logotipo, nombre, descripción y botón "Ver más"
- Modal con información detallada del negocio

## Elecciones del Usuario
- Fuente de datos: API propia (FastAPI + MongoDB)
- Espacio publicitario: Banner con carrusel de imágenes
- Geolocalización: En tiempo real del usuario
- Diseño: Vanguardista, moderno y profesional

## User Personas
1. **Usuario Local**: Busca negocios cercanos para servicios inmediatos
2. **Turista/Visitante**: Explora opciones de restaurantes, hoteles y transporte
3. **Administrador**: Gestiona negocios y banners publicitarios

## Core Requirements
- [x] API REST para negocios y banners
- [x] Geolocalización del navegador
- [x] Cálculo de distancia (Haversine formula)
- [x] Filtrado por tipo de negocio
- [x] Carrusel de banners publicitarios
- [x] Cards de negocios con información básica
- [x] Modal de detalle completo
- [x] Diseño dark theme vanguardista

## Implementación Completada (Enero 2026)
- Backend: FastAPI con endpoints /api/businesses, /api/banners, /api/seed
- Frontend: React con Shadcn UI components
- Base de datos: MongoDB con modelos Business y Banner
- Diseño: Dark theme (#050505), Electric Lime (#CCFF00), fuentes Syne + Outfit

## Backlog (P0-P2)
### P0 (Crítico) - DONE
- [x] CRUD de negocios
- [x] Filtrado por tipo
- [x] Modal de detalle
- [x] Carrusel de banners

### P1 (Importante)
- [ ] Panel de administración para negocios
- [ ] Búsqueda por nombre
- [ ] Favoritos del usuario
- [ ] Autenticación de usuarios

### P2 (Nice to have)
- [ ] Reviews y comentarios
- [ ] Integración con mapas (Google Maps)
- [ ] Notificaciones push para ofertas
- [ ] PWA support

## Next Tasks
1. Panel de administración para CRUD de negocios
2. Sistema de autenticación
3. Búsqueda avanzada con texto
