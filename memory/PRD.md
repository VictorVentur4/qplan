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

## Fase 2: Autenticación y Panel Admin
- Sistema de registro: Nombre Completo, Email, Teléfono, Contraseña, Confirmación
- Validación de email y teléfono
- Login con email y contraseña
- Panel de administración completo con CRUD de negocios y banners

## User Personas
1. **Usuario Final**: Busca negocios cercanos, puede registrarse
2. **Administrador**: Gestiona negocios, banners y usuarios
3. **Turista/Visitante**: Explora opciones sin cuenta

## Core Requirements
- [x] API REST para negocios y banners
- [x] Geolocalización del navegador
- [x] Cálculo de distancia (Haversine formula)
- [x] Filtrado por tipo de negocio
- [x] Carrusel de banners publicitarios
- [x] Cards de negocios con información básica
- [x] Modal de detalle completo
- [x] Sistema de autenticación JWT
- [x] Registro con validaciones
- [x] Panel de administración
- [x] CRUD completo de negocios y banners

## Implementación Completada
### MVP (Fase 1)
- Backend: FastAPI con endpoints públicos
- Frontend: React con componentes Shadcn UI
- Diseño: Dark theme (#050505), Electric Lime (#CCFF00)

### Fase 2 (Auth + Admin)
- Autenticación JWT con registro/login
- Panel admin con 4 pestañas: Dashboard, Negocios, Banners, Usuarios
- CRUD completo para negocios y banners
- Protección de rutas admin

## Credenciales Admin
- Email: admin@localvibe.mx
- Password: admin123

## Backlog (P0-P2)
### P0 (Crítico) - DONE
- [x] CRUD de negocios
- [x] Filtrado por tipo
- [x] Modal de detalle
- [x] Carrusel de banners
- [x] Sistema de autenticación
- [x] Panel de administración

### P1 (Importante)
- [ ] Búsqueda por nombre
- [ ] Favoritos del usuario
- [ ] Perfil de usuario editable

### P2 (Nice to have)
- [ ] Reviews y comentarios
- [ ] Integración con mapas
- [ ] Notificaciones push
- [ ] PWA support

## Next Tasks
1. Búsqueda por nombre de negocio
2. Sistema de favoritos
3. Edición de perfil de usuario
