from fastapi import FastAPI, APIRouter, Query, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import math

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

# Define Models
class Business(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: str  # restaurant, cafe, hotel, transport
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
    title: str
    link: Optional[str] = None
    active: bool = True
    order: int = 0

# Helper function to calculate distance between two coordinates
def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in km using Haversine formula"""
    R = 6371  # Earth's radius in km
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

# Routes
@api_router.get("/")
async def root():
    return {"message": "LocalVibe API - Descubre negocios cerca de ti"}

# Business endpoints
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
    
    # Calculate distance if user location is provided
    if lat is not None and lng is not None:
        for business in businesses:
            distance = calculate_distance(lat, lng, business["latitude"], business["longitude"])
            business["distance"] = round(distance, 2)
        
        # Filter by radius and sort by distance
        businesses = [b for b in businesses if b["distance"] <= radius]
        businesses.sort(key=lambda x: x["distance"])
    
    # Convert datetime to ISO string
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

@api_router.post("/businesses", response_model=dict)
async def create_business(business: BusinessCreate):
    """Create a new business"""
    business_obj = Business(**business.model_dump())
    doc = business_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.businesses.insert_one(doc)
    return {k: v for k, v in doc.items() if k != '_id'}

@api_router.delete("/businesses/{business_id}")
async def delete_business(business_id: str):
    """Delete a business"""
    result = await db.businesses.delete_one({"id": business_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Negocio no encontrado")
    return {"message": "Negocio eliminado exitosamente"}

# Banner endpoints
@api_router.get("/banners", response_model=List[dict])
async def get_banners(active_only: bool = True):
    """Get all banners"""
    query = {"active": True} if active_only else {}
    banners = await db.banners.find(query, {"_id": 0}).sort("order", 1).to_list(20)
    
    for banner in banners:
        if isinstance(banner.get('created_at'), datetime):
            banner['created_at'] = banner['created_at'].isoformat()
    
    return banners

@api_router.post("/banners", response_model=dict)
async def create_banner(banner: BannerCreate):
    """Create a new banner"""
    banner_obj = Banner(**banner.model_dump())
    doc = banner_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.banners.insert_one(doc)
    return {k: v for k, v in doc.items() if k != '_id'}

# Seed data endpoint
@api_router.post("/seed")
async def seed_data():
    """Seed the database with sample data"""
    
    # Check if data already exists
    existing_businesses = await db.businesses.count_documents({})
    if existing_businesses > 0:
        return {"message": "Los datos ya existen", "businesses": existing_businesses}
    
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
            "images": [
                "https://images.unsplash.com/photo-1553621042-f6e147245754?w=800"
            ],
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
            "images": [
                "https://images.unsplash.com/photo-1442512595331-e89e73853f31?w=800"
            ],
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
            "images": [
                "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=800"
            ],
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
            "images": [
                "https://images.unsplash.com/photo-1765728611608-4fc1e7940d51?w=800"
            ],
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
            "images": [
                "https://images.unsplash.com/photo-1570125909232-eb263c188f7e?w=800"
            ],
            "website": "https://tourexpress.mx",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    # Sample banners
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
    
    # Insert data
    await db.businesses.insert_many(businesses)
    await db.banners.insert_many(banners)
    
    return {
        "message": "Datos inicializados correctamente",
        "businesses_created": len(businesses),
        "banners_created": len(banners)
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
