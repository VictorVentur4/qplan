from fastapi import FastAPI, APIRouter, Query, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import math
import jwt
from passlib.context import CryptContext
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
JWT_SECRET = os.environ.get('JWT_SECRET', 'localvibe-secret-key-change-in-production')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# ==================== MODELS ====================

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    full_name: str
    email: str
    phone: str
    password_hash: str
    is_admin: bool = False
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=15)
    password: str = Field(..., min_length=6)
    confirm_password: str
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        # Remove spaces and dashes
        cleaned = re.sub(r'[\s\-]', '', v)
        if not re.match(r'^\+?[0-9]{10,15}$', cleaned):
            raise ValueError('Número de teléfono inválido')
        return cleaned
    
    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info):
        if 'password' in info.data and v != info.data['password']:
            raise ValueError('Las contraseñas no coinciden')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str
    phone: str
    is_admin: bool
    created_at: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class Business(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: str
    description: str
    logo: str
    address: str
    phone: str
    hours: str
    latitude: float
    longitude: float
    rating: float = 4.5
    images: List[str] = []
    website: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BusinessCreate(BaseModel):
    name: str = Field(..., min_length=2)
    type: str = Field(..., pattern="^(restaurant|cafe|hotel|transport)$")
    description: str = Field(..., min_length=10)
    logo: str
    address: str
    phone: str
    hours: str
    latitude: float
    longitude: float
    rating: float = Field(default=4.5, ge=0, le=5)
    images: List[str] = []
    website: Optional[str] = None

class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    logo: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    hours: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    rating: Optional[float] = None
    images: Optional[List[str]] = None
    website: Optional[str] = None

class Banner(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    image: str
    title: str
    link: Optional[str] = None
    active: bool = True
    order: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BannerCreate(BaseModel):
    image: str
    title: str = Field(..., min_length=2)
    link: Optional[str] = None
    active: bool = True
    order: int = 0

class BannerUpdate(BaseModel):
    image: Optional[str] = None
    title: Optional[str] = None
    link: Optional[str] = None
    active: Optional[bool] = None
    order: Optional[int] = None

# ==================== HELPER FUNCTIONS ====================

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in km using Haversine formula"""
    R = 6371
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(user_id: str, email: str, is_admin: bool) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    payload = {
        "sub": user_id,
        "email": email,
        "is_admin": is_admin,
        "exp": expire
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if user is None:
            raise HTTPException(status_code=401, detail="Usuario no encontrado")
        
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")

async def get_admin_user(current_user: dict = Depends(get_current_user)):
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Acceso denegado. Se requieren permisos de administrador.")
    return current_user

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    """Register a new user"""
    # Check if email already exists
    existing_user = await db.users.find_one({"email": user_data.email.lower()})
    if existing_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # Check if phone already exists
    existing_phone = await db.users.find_one({"phone": user_data.phone})
    if existing_phone:
        raise HTTPException(status_code=400, detail="El teléfono ya está registrado")
    
    # Create user
    user = User(
        full_name=user_data.full_name,
        email=user_data.email.lower(),
        phone=user_data.phone,
        password_hash=hash_password(user_data.password),
        is_admin=False
    )
    
    doc = user.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.users.insert_one(doc)
    
    # Generate token
    token = create_access_token(user.id, user.email, user.is_admin)
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            phone=user.phone,
            is_admin=user.is_admin,
            created_at=doc['created_at']
        )
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Login user"""
    user = await db.users.find_one({"email": credentials.email.lower()}, {"_id": 0})
    
    if not user:
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    
    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    
    if not user.get("is_active", True):
        raise HTTPException(status_code=401, detail="Cuenta desactivada")
    
    # Generate token
    token = create_access_token(user["id"], user["email"], user.get("is_admin", False))
    
    created_at = user.get('created_at', '')
    if isinstance(created_at, datetime):
        created_at = created_at.isoformat()
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user["id"],
            full_name=user["full_name"],
            email=user["email"],
            phone=user["phone"],
            is_admin=user.get("is_admin", False),
            created_at=created_at
        )
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    created_at = current_user.get('created_at', '')
    if isinstance(created_at, datetime):
        created_at = created_at.isoformat()
    
    return UserResponse(
        id=current_user["id"],
        full_name=current_user["full_name"],
        email=current_user["email"],
        phone=current_user["phone"],
        is_admin=current_user.get("is_admin", False),
        created_at=created_at
    )

# ==================== PUBLIC ROUTES ====================

@api_router.get("/")
async def root():
    return {"message": "LocalVibe API - Descubre negocios cerca de ti"}

@api_router.get("/businesses", response_model=List[dict])
async def get_businesses(
    type: Optional[str] = Query(None, description="Filter by business type"),
    lat: Optional[float] = Query(None, description="User latitude"),
    lng: Optional[float] = Query(None, description="User longitude"),
    radius: float = Query(10.0, description="Search radius in km")
):
    """Get all businesses with optional filters"""
    query = {}
    if type:
        query["type"] = type
    
    businesses = await db.businesses.find(query, {"_id": 0}).to_list(100)
    
    if lat is not None and lng is not None:
        for business in businesses:
            distance = calculate_distance(lat, lng, business["latitude"], business["longitude"])
            business["distance"] = round(distance, 2)
        
        businesses = [b for b in businesses if b["distance"] <= radius]
        businesses.sort(key=lambda x: x["distance"])
    
    for business in businesses:
        if isinstance(business.get('created_at'), datetime):
            business['created_at'] = business['created_at'].isoformat()
    
    return businesses

@api_router.get("/businesses/{business_id}")
async def get_business(business_id: str):
    """Get a specific business by ID"""
    business = await db.businesses.find_one({"id": business_id}, {"_id": 0})
    if not business:
        raise HTTPException(status_code=404, detail="Negocio no encontrado")
    
    if isinstance(business.get('created_at'), datetime):
        business['created_at'] = business['created_at'].isoformat()
    
    return business

@api_router.get("/banners", response_model=List[dict])
async def get_banners(active_only: bool = True):
    """Get all banners"""
    query = {"active": True} if active_only else {}
    banners = await db.banners.find(query, {"_id": 0}).sort("order", 1).to_list(20)
    
    for banner in banners:
        if isinstance(banner.get('created_at'), datetime):
            banner['created_at'] = banner['created_at'].isoformat()
    
    return banners

# ==================== ADMIN ROUTES ====================

@api_router.post("/admin/businesses", response_model=dict)
async def admin_create_business(business: BusinessCreate, admin: dict = Depends(get_admin_user)):
    """Create a new business (Admin only)"""
    business_obj = Business(**business.model_dump())
    doc = business_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.businesses.insert_one(doc)
    return {k: v for k, v in doc.items() if k != '_id'}

@api_router.put("/admin/businesses/{business_id}", response_model=dict)
async def admin_update_business(business_id: str, business: BusinessUpdate, admin: dict = Depends(get_admin_user)):
    """Update a business (Admin only)"""
    existing = await db.businesses.find_one({"id": business_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Negocio no encontrado")
    
    update_data = {k: v for k, v in business.model_dump().items() if v is not None}
    
    if update_data:
        await db.businesses.update_one({"id": business_id}, {"$set": update_data})
    
    updated = await db.businesses.find_one({"id": business_id}, {"_id": 0})
    if isinstance(updated.get('created_at'), datetime):
        updated['created_at'] = updated['created_at'].isoformat()
    
    return updated

@api_router.delete("/admin/businesses/{business_id}")
async def admin_delete_business(business_id: str, admin: dict = Depends(get_admin_user)):
    """Delete a business (Admin only)"""
    result = await db.businesses.delete_one({"id": business_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Negocio no encontrado")
    return {"message": "Negocio eliminado exitosamente"}

@api_router.post("/admin/banners", response_model=dict)
async def admin_create_banner(banner: BannerCreate, admin: dict = Depends(get_admin_user)):
    """Create a new banner (Admin only)"""
    banner_obj = Banner(**banner.model_dump())
    doc = banner_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.banners.insert_one(doc)
    return {k: v for k, v in doc.items() if k != '_id'}

@api_router.put("/admin/banners/{banner_id}", response_model=dict)
async def admin_update_banner(banner_id: str, banner: BannerUpdate, admin: dict = Depends(get_admin_user)):
    """Update a banner (Admin only)"""
    existing = await db.banners.find_one({"id": banner_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Banner no encontrado")
    
    update_data = {k: v for k, v in banner.model_dump().items() if v is not None}
    
    if update_data:
        await db.banners.update_one({"id": banner_id}, {"$set": update_data})
    
    updated = await db.banners.find_one({"id": banner_id}, {"_id": 0})
    if isinstance(updated.get('created_at'), datetime):
        updated['created_at'] = updated['created_at'].isoformat()
    
    return updated

@api_router.delete("/admin/banners/{banner_id}")
async def admin_delete_banner(banner_id: str, admin: dict = Depends(get_admin_user)):
    """Delete a banner (Admin only)"""
    result = await db.banners.delete_one({"id": banner_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Banner no encontrado")
    return {"message": "Banner eliminado exitosamente"}

@api_router.get("/admin/banners", response_model=List[dict])
async def admin_get_all_banners(admin: dict = Depends(get_admin_user)):
    """Get all banners including inactive (Admin only)"""
    banners = await db.banners.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    
    for banner in banners:
        if isinstance(banner.get('created_at'), datetime):
            banner['created_at'] = banner['created_at'].isoformat()
    
    return banners

@api_router.get("/admin/users", response_model=List[dict])
async def admin_get_users(admin: dict = Depends(get_admin_user)):
    """Get all users (Admin only)"""
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).to_list(100)
    
    for user in users:
        if isinstance(user.get('created_at'), datetime):
            user['created_at'] = user['created_at'].isoformat()
    
    return users

@api_router.get("/admin/stats")
async def admin_get_stats(admin: dict = Depends(get_admin_user)):
    """Get dashboard statistics (Admin only)"""
    businesses_count = await db.businesses.count_documents({})
    banners_count = await db.banners.count_documents({})
    users_count = await db.users.count_documents({})
    active_banners = await db.banners.count_documents({"active": True})
    
    # Count by business type
    types_pipeline = [
        {"$group": {"_id": "$type", "count": {"$sum": 1}}}
    ]
    types_result = await db.businesses.aggregate(types_pipeline).to_list(10)
    business_types = {item["_id"]: item["count"] for item in types_result}
    
    return {
        "total_businesses": businesses_count,
        "total_banners": banners_count,
        "active_banners": active_banners,
        "total_users": users_count,
        "business_by_type": business_types
    }

# ==================== SEED DATA ====================

@api_router.post("/seed")
async def seed_data():
    """Seed the database with sample data"""
    
    existing_businesses = await db.businesses.count_documents({})
    if existing_businesses > 0:
        return {"message": "Los datos ya existen", "businesses": existing_businesses}
    
    # Create admin user if not exists
    admin_exists = await db.users.find_one({"email": "admin@localvibe.mx"})
    if not admin_exists:
        admin_user = User(
            full_name="Administrador",
            email="admin@localvibe.mx",
            phone="+525512345678",
            password_hash=hash_password("admin123"),
            is_admin=True
        )
        admin_doc = admin_user.model_dump()
        admin_doc['created_at'] = admin_doc['created_at'].isoformat()
        await db.users.insert_one(admin_doc)
    
    # Sample businesses
    businesses = [
        {
            "id": str(uuid.uuid4()),
            "name": "La Parrilla Dorada",
            "type": "restaurant",
            "description": "Restaurante de cortes premium y cocina tradicional mexicana. Ambiente familiar con terraza al aire libre.",
            "logo": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=100&h=100&fit=crop",
            "address": "Av. Insurgentes Sur 1234, CDMX",
            "phone": "+52 55 1234 5678",
            "hours": "12:00 - 23:00",
            "latitude": 19.4326,
            "longitude": -99.1332,
            "rating": 4.7,
            "images": [
                "https://images.unsplash.com/photo-1767500263347-4eef1b448fc2?w=800",
                "https://images.unsplash.com/photo-1759922221495-78755ac90d70?w=800"
            ],
            "website": "https://laparrilladorda.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Sushi Zen",
            "type": "restaurant",
            "description": "Auténtica cocina japonesa con ingredientes frescos importados. Experiencia omakase disponible.",
            "logo": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=100&h=100&fit=crop",
            "address": "Polanco, Miguel Hidalgo, CDMX",
            "phone": "+52 55 2345 6789",
            "hours": "13:00 - 22:00",
            "latitude": 19.4400,
            "longitude": -99.1900,
            "rating": 4.9,
            "images": ["https://images.unsplash.com/photo-1553621042-f6e147245754?w=800"],
            "website": "https://sushizen.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Café Artesanal",
            "type": "cafe",
            "description": "Café de especialidad con granos de Oaxaca y Chiapas. Repostería artesanal hecha en casa.",
            "logo": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=100&h=100&fit=crop",
            "address": "Roma Norte, Cuauhtémoc, CDMX",
            "phone": "+52 55 3456 7890",
            "hours": "07:00 - 20:00",
            "latitude": 19.4200,
            "longitude": -99.1600,
            "rating": 4.6,
            "images": [
                "https://images.unsplash.com/photo-1745152839498-92c0799ff8d6?w=800",
                "https://images.unsplash.com/photo-1766970421184-e3bc69e07dfc?w=800"
            ],
            "website": None,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "The Coffee Lab",
            "type": "cafe",
            "description": "Laboratorio de café con métodos de extracción innovadores. Cursos de barismo disponibles.",
            "logo": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=100&h=100&fit=crop",
            "address": "Condesa, Cuauhtémoc, CDMX",
            "phone": "+52 55 4567 8901",
            "hours": "08:00 - 21:00",
            "latitude": 19.4150,
            "longitude": -99.1700,
            "rating": 4.8,
            "images": ["https://images.unsplash.com/photo-1442512595331-e89e73853f31?w=800"],
            "website": "https://thecoffeelab.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Hotel Boutique Luna",
            "type": "hotel",
            "description": "Hotel boutique de diseño con 25 habitaciones únicas. Spa y restaurante gourmet incluidos.",
            "logo": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=100&h=100&fit=crop",
            "address": "Coyoacán, CDMX",
            "phone": "+52 55 5678 9012",
            "hours": "24 horas",
            "latitude": 19.3500,
            "longitude": -99.1600,
            "rating": 4.8,
            "images": [
                "https://images.unsplash.com/photo-1768346564825-6f90c0b89e2e?w=800",
                "https://images.unsplash.com/photo-1759038085935-b2f14c2c04a7?w=800"
            ],
            "website": "https://hotelluna.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Gran Hotel Centro",
            "type": "hotel",
            "description": "Hotel histórico en el corazón del Centro Histórico. Vista panorámica al Zócalo.",
            "logo": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=100&h=100&fit=crop",
            "address": "Centro Histórico, CDMX",
            "phone": "+52 55 6789 0123",
            "hours": "24 horas",
            "latitude": 19.4330,
            "longitude": -99.1340,
            "rating": 4.5,
            "images": ["https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=800"],
            "website": "https://granhotelcentro.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "EcoRide CDMX",
            "type": "transport",
            "description": "Servicio de transporte ejecutivo con vehículos eléctricos. Traslados aeropuerto y corporativos.",
            "logo": "https://images.unsplash.com/photo-1449965408869-eaa3f722e40d?w=100&h=100&fit=crop",
            "address": "Servicio en toda CDMX",
            "phone": "+52 55 7890 1234",
            "hours": "24 horas",
            "latitude": 19.4280,
            "longitude": -99.1280,
            "rating": 4.7,
            "images": ["https://images.unsplash.com/photo-1765728611608-4fc1e7940d51?w=800"],
            "website": "https://ecoridecdmx.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Tour Express",
            "type": "transport",
            "description": "Tours guiados en autobús panorámico. Recorridos por los principales puntos turísticos.",
            "logo": "https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=100&h=100&fit=crop",
            "address": "Reforma, CDMX",
            "phone": "+52 55 8901 2345",
            "hours": "08:00 - 20:00",
            "latitude": 19.4270,
            "longitude": -99.1670,
            "rating": 4.4,
            "images": ["https://images.unsplash.com/photo-1570125909232-eb263c188f7e?w=800"],
            "website": "https://tourexpress.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    banners = [
        {
            "id": str(uuid.uuid4()),
            "image": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=1200&h=400&fit=crop",
            "title": "Descubre los mejores restaurantes de tu zona",
            "link": None,
            "active": True,
            "order": 1,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "image": "https://images.unsplash.com/photo-1445116572660-236099ec97a0?w=1200&h=400&fit=crop",
            "title": "Cafeterías con ambiente único",
            "link": None,
            "active": True,
            "order": 2,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=1200&h=400&fit=crop",
            "title": "Hoteles boutique exclusivos",
            "link": None,
            "active": True,
            "order": 3,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    await db.businesses.insert_many(businesses)
    await db.banners.insert_many(banners)
    
    return {
        "message": "Datos inicializados correctamente",
        "businesses_created": len(businesses),
        "banners_created": len(banners),
        "admin_credentials": {
            "email": "admin@localvibe.mx",
            "password": "admin123"
        }
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
