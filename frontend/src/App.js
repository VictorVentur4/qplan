import { useState, useEffect, useCallback } from "react";
import "@/App.css";
import axios from "axios";
import { Toaster, toast } from "sonner";
import { 
  MapPin, 
  Star, 
  Phone, 
  Clock, 
  Globe, 
  ChevronLeft, 
  ChevronRight,
  Utensils,
  Coffee,
  Hotel,
  Car,
  Navigation,
  X,
  Loader2
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import {
  Carousel,
  CarouselContent,
  CarouselItem,
  CarouselPrevious,
  CarouselNext,
} from "@/components/ui/carousel";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const businessTypes = [
  { value: "restaurant", label: "Restaurantes", icon: Utensils },
  { value: "cafe", label: "Cafeterías", icon: Coffee },
  { value: "hotel", label: "Hoteles", icon: Hotel },
  { value: "transport", label: "Transporte", icon: Car },
];

function App() {
  const [businesses, setBusinesses] = useState([]);
  const [banners, setBanners] = useState([]);
  const [selectedType, setSelectedType] = useState("restaurant");
  const [selectedBusiness, setSelectedBusiness] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [userLocation, setUserLocation] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [locationError, setLocationError] = useState(null);

  // Get user's geolocation
  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setUserLocation({
            lat: position.coords.latitude,
            lng: position.coords.longitude,
          });
          setLocationError(null);
        },
        (error) => {
          console.error("Error getting location:", error);
          setLocationError("No pudimos obtener tu ubicación. Mostrando todos los negocios.");
          // Default to CDMX center
          setUserLocation({
            lat: 19.4326,
            lng: -99.1332,
          });
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
      );
    } else {
      setLocationError("Tu navegador no soporta geolocalización.");
      setUserLocation({
        lat: 19.4326,
        lng: -99.1332,
      });
    }
  }, []);

  // Seed data on first load
  const seedData = useCallback(async () => {
    try {
      await axios.post(`${API}/seed`);
    } catch (error) {
      console.error("Error seeding data:", error);
    }
  }, []);

  // Fetch banners
  const fetchBanners = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/banners`);
      setBanners(response.data);
    } catch (error) {
      console.error("Error fetching banners:", error);
    }
  }, []);

  // Fetch businesses
  const fetchBusinesses = useCallback(async () => {
    if (!userLocation) return;
    
    setIsLoading(true);
    try {
      const params = new URLSearchParams({
        type: selectedType,
        lat: userLocation.lat.toString(),
        lng: userLocation.lng.toString(),
        radius: "50",
      });
      
      const response = await axios.get(`${API}/businesses?${params}`);
      setBusinesses(response.data);
    } catch (error) {
      console.error("Error fetching businesses:", error);
      toast.error("Error al cargar los negocios");
    } finally {
      setIsLoading(false);
    }
  }, [selectedType, userLocation]);

  // Initial data load
  useEffect(() => {
    seedData();
    fetchBanners();
  }, [seedData, fetchBanners]);

  // Fetch businesses when type or location changes
  useEffect(() => {
    if (userLocation) {
      fetchBusinesses();
    }
  }, [fetchBusinesses, userLocation]);

  const handleViewMore = (business) => {
    setSelectedBusiness(business);
    setIsModalOpen(true);
  };

  const getTypeIcon = (type) => {
    const typeData = businessTypes.find((t) => t.value === type);
    return typeData ? typeData.icon : MapPin;
  };

  return (
    <div className="min-h-screen bg-[#050505]">
      <Toaster position="top-right" theme="dark" />
      
      {/* Hero Glow Effect */}
      <div className="hero-glow fixed inset-0 pointer-events-none z-0" />
      
      <div className="relative z-10">
        {/* Header */}
        <header className="sticky top-0 z-50 glass border-b border-white/10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-[#CCFF00] flex items-center justify-center">
                  <MapPin className="w-5 h-5 text-black" />
                </div>
                <h1 className="text-2xl font-bold text-white tracking-tight">
                  Local<span className="text-[#CCFF00]">Vibe</span>
                </h1>
              </div>
              
              {userLocation && (
                <div className="flex items-center gap-2 text-sm text-[#A3A3A3]">
                  <Navigation className="w-4 h-4 text-[#CCFF00]" />
                  <span className="hidden sm:inline">Ubicación activa</span>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Banner Carousel */}
          <section className="mb-10 animate-fade-in" data-testid="banner-section">
            {banners.length > 0 ? (
              <Carousel
                opts={{
                  align: "start",
                  loop: true,
                }}
                className="w-full"
              >
                <CarouselContent>
                  {banners.map((banner, index) => (
                    <CarouselItem key={banner.id}>
                      <div className="relative h-48 sm:h-64 lg:h-80 rounded-3xl overflow-hidden">
                        <img
                          src={banner.image}
                          alt={banner.title}
                          className="w-full h-full object-cover"
                          data-testid={`banner-image-${index}`}
                        />
                        <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />
                        <div className="absolute bottom-0 left-0 right-0 p-6 sm:p-8">
                          <h2 className="text-xl sm:text-2xl lg:text-3xl font-bold text-white">
                            {banner.title}
                          </h2>
                        </div>
                      </div>
                    </CarouselItem>
                  ))}
                </CarouselContent>
                <CarouselPrevious 
                  className="left-4 bg-black/50 border-white/20 text-white hover:bg-black/70"
                  data-testid="carousel-prev"
                />
                <CarouselNext 
                  className="right-4 bg-black/50 border-white/20 text-white hover:bg-black/70"
                  data-testid="carousel-next"
                />
              </Carousel>
            ) : (
              <div className="h-48 sm:h-64 lg:h-80 rounded-3xl bg-[#0A0A0A] animate-pulse" />
            )}
          </section>

          {/* Location Warning */}
          {locationError && (
            <div className="mb-6 p-4 rounded-xl bg-[#171717] border border-[#262626] text-[#A3A3A3] text-sm animate-fade-in">
              <div className="flex items-center gap-2">
                <MapPin className="w-4 h-4 text-[#CCFF00]" />
                {locationError}
              </div>
            </div>
          )}

          {/* Filter Section */}
          <section className="mb-8 animate-fade-in stagger-1" data-testid="filter-section">
            <div className="flex flex-col sm:flex-row sm:items-center gap-4 justify-between">
              <div>
                <h2 className="text-xl sm:text-2xl font-bold text-white mb-1">
                  Negocios cercanos
                </h2>
                <p className="text-[#A3A3A3] text-sm">
                  Descubre los mejores lugares cerca de ti
                </p>
              </div>
              
              <Select
                value={selectedType}
                onValueChange={setSelectedType}
                data-testid="business-type-filter"
              >
                <SelectTrigger 
                  className="w-full sm:w-[220px] bg-[#0A0A0A] border-[#262626] text-white rounded-xl h-12"
                  data-testid="filter-trigger"
                >
                  <SelectValue placeholder="Tipo de negocio" />
                </SelectTrigger>
                <SelectContent className="bg-[#0A0A0A] border-[#262626]">
                  {businessTypes.map((type) => {
                    const Icon = type.icon;
                    return (
                      <SelectItem
                        key={type.value}
                        value={type.value}
                        className="text-white hover:bg-[#171717] focus:bg-[#171717] cursor-pointer"
                        data-testid={`filter-option-${type.value}`}
                      >
                        <div className="flex items-center gap-2">
                          <Icon className="w-4 h-4 text-[#CCFF00]" />
                          {type.label}
                        </div>
                      </SelectItem>
                    );
                  })}
                </SelectContent>
              </Select>
            </div>
          </section>

          {/* Business Cards Grid */}
          <section data-testid="businesses-grid">
            {isLoading ? (
              <div className="flex items-center justify-center py-20">
                <Loader2 className="w-8 h-8 text-[#CCFF00] animate-spin" />
              </div>
            ) : businesses.length > 0 ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {businesses.map((business, index) => (
                  <BusinessCard
                    key={business.id}
                    business={business}
                    onViewMore={handleViewMore}
                    index={index}
                    TypeIcon={getTypeIcon(business.type)}
                  />
                ))}
              </div>
            ) : (
              <div className="text-center py-20">
                <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-[#171717] flex items-center justify-center">
                  <MapPin className="w-8 h-8 text-[#A3A3A3]" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">
                  No hay negocios cerca
                </h3>
                <p className="text-[#A3A3A3] text-sm">
                  No encontramos {businessTypes.find(t => t.value === selectedType)?.label.toLowerCase()} en tu área
                </p>
              </div>
            )}
          </section>
        </main>

        {/* Business Detail Modal */}
        <BusinessModal
          business={selectedBusiness}
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          TypeIcon={selectedBusiness ? getTypeIcon(selectedBusiness.type) : MapPin}
        />
      </div>
    </div>
  );
}

// Business Card Component
function BusinessCard({ business, onViewMore, index, TypeIcon }) {
  return (
    <Card
      className="glass card-hover rounded-3xl overflow-hidden opacity-0 animate-slide-up"
      style={{ animationDelay: `${index * 0.1}s`, animationFillMode: 'forwards' }}
      data-testid={`business-card-${business.id}`}
    >
      <CardContent className="p-0">
        <div className="p-6">
          {/* Logo and Rating */}
          <div className="flex items-start justify-between mb-4">
            <div className="w-16 h-16 rounded-2xl overflow-hidden bg-[#171717] flex-shrink-0">
              <img
                src={business.logo}
                alt={business.name}
                className="w-full h-full object-cover"
                data-testid={`business-logo-${business.id}`}
              />
            </div>
            <div className="flex items-center gap-1 bg-[#171717] px-2 py-1 rounded-full">
              <Star className="w-3.5 h-3.5 text-[#CCFF00] fill-[#CCFF00]" />
              <span className="text-sm font-medium text-white">{business.rating}</span>
            </div>
          </div>

          {/* Business Info */}
          <div className="mb-4">
            <div className="flex items-center gap-2 mb-1">
              <TypeIcon className="w-4 h-4 text-[#CCFF00]" />
              <span className="text-xs text-[#A3A3A3] uppercase tracking-wide">
                {businessTypes.find(t => t.value === business.type)?.label}
              </span>
            </div>
            <h3 className="text-lg font-bold text-white mb-2 line-clamp-1">
              {business.name}
            </h3>
            <p className="text-sm text-[#A3A3A3] line-clamp-2">
              {business.description}
            </p>
          </div>

          {/* Distance */}
          {business.distance !== undefined && (
            <div className="flex items-center gap-1 text-sm text-[#A3A3A3] mb-4">
              <Navigation className="w-3.5 h-3.5 text-[#CCFF00]" />
              <span>{business.distance} km de distancia</span>
            </div>
          )}

          {/* CTA Button */}
          <Button
            onClick={() => onViewMore(business)}
            className="w-full bg-[#CCFF00] text-black font-bold rounded-full hover:bg-[#B3E600] transition-all active:scale-95"
            data-testid={`view-more-btn-${business.id}`}
          >
            Ver más
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}

// Business Modal Component
function BusinessModal({ business, isOpen, onClose, TypeIcon }) {
  if (!business) return null;

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent 
        className="glass border-white/10 rounded-3xl max-w-2xl max-h-[90vh] overflow-y-auto"
        data-testid="business-modal"
      >
        <DialogHeader>
          <div className="flex items-center gap-2 text-[#CCFF00] text-sm mb-2">
            <TypeIcon className="w-4 h-4" />
            <span className="uppercase tracking-wide">
              {businessTypes.find(t => t.value === business.type)?.label}
            </span>
          </div>
          <DialogTitle className="text-2xl font-bold text-white">
            {business.name}
          </DialogTitle>
          <DialogDescription className="text-[#A3A3A3]">
            {business.description}
          </DialogDescription>
        </DialogHeader>

        {/* Business Images */}
        {business.images && business.images.length > 0 && (
          <div className="mt-4">
            <Carousel className="w-full">
              <CarouselContent>
                {business.images.map((image, index) => (
                  <CarouselItem key={index}>
                    <div className="h-48 sm:h-64 rounded-2xl overflow-hidden">
                      <img
                        src={image}
                        alt={`${business.name} - Imagen ${index + 1}`}
                        className="w-full h-full object-cover"
                        data-testid={`modal-image-${index}`}
                      />
                    </div>
                  </CarouselItem>
                ))}
              </CarouselContent>
              {business.images.length > 1 && (
                <>
                  <CarouselPrevious className="left-2 bg-black/50 border-white/20 text-white hover:bg-black/70" />
                  <CarouselNext className="right-2 bg-black/50 border-white/20 text-white hover:bg-black/70" />
                </>
              )}
            </Carousel>
          </div>
        )}

        {/* Business Details */}
        <div className="mt-6 space-y-4">
          <div className="flex items-center gap-1 bg-[#171717] px-3 py-1.5 rounded-full w-fit">
            <Star className="w-4 h-4 text-[#CCFF00] fill-[#CCFF00]" />
            <span className="font-medium text-white">{business.rating}</span>
            <span className="text-[#A3A3A3] text-sm">/ 5.0</span>
          </div>

          <div className="grid gap-4">
            <div className="flex items-start gap-3 p-4 rounded-2xl bg-[#0A0A0A] border border-[#262626]">
              <MapPin className="w-5 h-5 text-[#CCFF00] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm text-[#A3A3A3] mb-1">Dirección</p>
                <p className="text-white">{business.address}</p>
              </div>
            </div>

            <div className="flex items-start gap-3 p-4 rounded-2xl bg-[#0A0A0A] border border-[#262626]">
              <Phone className="w-5 h-5 text-[#CCFF00] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm text-[#A3A3A3] mb-1">Teléfono</p>
                <a 
                  href={`tel:${business.phone}`} 
                  className="text-white hover:text-[#CCFF00] transition-colors"
                >
                  {business.phone}
                </a>
              </div>
            </div>

            <div className="flex items-start gap-3 p-4 rounded-2xl bg-[#0A0A0A] border border-[#262626]">
              <Clock className="w-5 h-5 text-[#CCFF00] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm text-[#A3A3A3] mb-1">Horario</p>
                <p className="text-white">{business.hours}</p>
              </div>
            </div>

            {business.website && (
              <div className="flex items-start gap-3 p-4 rounded-2xl bg-[#0A0A0A] border border-[#262626]">
                <Globe className="w-5 h-5 text-[#CCFF00] flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm text-[#A3A3A3] mb-1">Sitio web</p>
                  <a 
                    href={business.website}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-[#CCFF00] hover:underline"
                  >
                    {business.website}
                  </a>
                </div>
              </div>
            )}

            {business.distance !== undefined && (
              <div className="flex items-start gap-3 p-4 rounded-2xl bg-[#0A0A0A] border border-[#262626]">
                <Navigation className="w-5 h-5 text-[#CCFF00] flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm text-[#A3A3A3] mb-1">Distancia</p>
                  <p className="text-white">{business.distance} km desde tu ubicación</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="mt-6 flex gap-3">
          <Button
            variant="outline"
            onClick={onClose}
            className="flex-1 border-[#262626] text-white hover:bg-[#171717] rounded-full"
            data-testid="modal-close-btn"
          >
            Cerrar
          </Button>
          {business.phone && (
            <Button
              asChild
              className="flex-1 bg-[#CCFF00] text-black font-bold rounded-full hover:bg-[#B3E600]"
              data-testid="modal-call-btn"
            >
              <a href={`tel:${business.phone}`}>
                <Phone className="w-4 h-4 mr-2" />
                Llamar
              </a>
            </Button>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}

export default App;
