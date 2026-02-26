import { useState, useEffect, useCallback, createContext, useContext } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import axios from "axios";
import { Toaster, toast } from "sonner";
import { 
  MapPin, 
  Star, 
  Phone, 
  Clock, 
  Globe, 
  Utensils,
  Coffee,
  Hotel,
  Car,
  Navigation,
  Loader2,
  LogOut,
  Settings,
  User,
  Plus,
  Pencil,
  Trash2,
  Eye,
  EyeOff,
  BarChart3,
  Image,
  Store,
  Users,
  ChevronLeft,
  Check,
  X
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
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
  DialogFooter,
} from "@/components/ui/dialog";
import {
  Carousel,
  CarouselContent,
  CarouselItem,
  CarouselPrevious,
  CarouselNext,
} from "@/components/ui/carousel";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Switch } from "@/components/ui/switch";
import { Textarea } from "@/components/ui/textarea";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const businessTypes = [
  { value: "restaurant", label: "Restaurantes", icon: Utensils },
  { value: "cafe", label: "Cafeterías", icon: Coffee },
  { value: "hotel", label: "Hoteles", icon: Hotel },
  { value: "transport", label: "Transporte", icon: Car },
];

// Auth Context
const AuthContext = createContext(null);

export const useAuth = () => useContext(AuthContext);

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const verifyToken = async () => {
      if (token) {
        try {
          const response = await axios.get(`${API}/auth/me`, {
            headers: { Authorization: `Bearer ${token}` }
          });
          setUser(response.data);
        } catch (error) {
          localStorage.removeItem("token");
          setToken(null);
          setUser(null);
        }
      }
      setLoading(false);
    };
    verifyToken();
  }, [token]);

  const login = (newToken, userData) => {
    localStorage.setItem("token", newToken);
    setToken(newToken);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
    window.location.href = "/";
  };

  return (
    <AuthContext.Provider value={{ user, token, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

// Protected Route Component
const ProtectedRoute = ({ children, adminOnly = false }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-[#CCFF00] animate-spin" />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (adminOnly && !user.is_admin) {
    return <Navigate to="/" replace />;
  }

  return children;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Toaster position="top-right" theme="dark" />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<AuthPage />} />
          <Route path="/register" element={<AuthPage isRegister />} />
          <Route
            path="/admin/*"
            element={
              <ProtectedRoute adminOnly>
                <AdminPanel />
              </ProtectedRoute>
            }
          />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

// ==================== AUTH PAGE ====================
function AuthPage({ isRegister = false }) {
  const [isLogin, setIsLogin] = useState(!isRegister);
  const [isLoading, setIsLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const { login, user } = useAuth();
  const navigate = useNavigate();

  // Form state
  const [formData, setFormData] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    confirm_password: ""
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (user) {
      navigate(user.is_admin ? "/admin" : "/");
    }
  }, [user, navigate]);

  const validateEmail = (email) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  };

  const validateForm = () => {
    const newErrors = {};

    if (!isLogin) {
      if (!formData.full_name || formData.full_name.length < 2) {
        newErrors.full_name = "El nombre debe tener al menos 2 caracteres";
      }
      if (!formData.phone || formData.phone.length < 10) {
        newErrors.phone = "Ingresa un número de teléfono válido";
      }
      if (formData.password !== formData.confirm_password) {
        newErrors.confirm_password = "Las contraseñas no coinciden";
      }
    }

    if (!validateEmail(formData.email)) {
      newErrors.email = "Ingresa un email válido";
    }

    if (!formData.password || formData.password.length < 6) {
      newErrors.password = "La contraseña debe tener al menos 6 caracteres";
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) return;

    setIsLoading(true);
    try {
      const endpoint = isLogin ? "/auth/login" : "/auth/register";
      const payload = isLogin 
        ? { email: formData.email, password: formData.password }
        : formData;

      const response = await axios.post(`${API}${endpoint}`, payload);
      
      login(response.data.access_token, response.data.user);
      toast.success(isLogin ? "¡Bienvenido!" : "¡Cuenta creada exitosamente!");
      
      // Force navigation with window.location for reliable redirect
      setTimeout(() => {
        window.location.href = response.data.user.is_admin ? "/admin" : "/";
      }, 500);
    } catch (error) {
      const message = error.response?.data?.detail || "Error en la autenticación";
      toast.error(message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] flex items-center justify-center p-4">
      <div className="hero-glow fixed inset-0 pointer-events-none z-0" />
      
      <Card className="w-full max-w-md glass border-white/10 rounded-3xl relative z-10" data-testid="auth-card">
        <CardHeader className="text-center pb-2">
          <div className="flex items-center justify-center gap-2 mb-4">
            <div className="w-10 h-10 rounded-full bg-[#CCFF00] flex items-center justify-center">
              <MapPin className="w-5 h-5 text-black" />
            </div>
            <span className="text-2xl font-bold text-white">
              Local<span className="text-[#CCFF00]">Vibe</span>
            </span>
          </div>
          <CardTitle className="text-xl text-white">
            {isLogin ? "Iniciar Sesión" : "Crear Cuenta"}
          </CardTitle>
        </CardHeader>
        
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {!isLogin && (
              <>
                <div className="space-y-2">
                  <Label htmlFor="full_name" className="text-[#A3A3A3]">Nombre Completo</Label>
                  <Input
                    id="full_name"
                    name="full_name"
                    type="text"
                    placeholder="Juan Pérez"
                    value={formData.full_name}
                    onChange={handleChange}
                    className="bg-[#0A0A0A] border-[#262626] text-white rounded-xl h-12"
                    data-testid="input-full-name"
                  />
                  {errors.full_name && (
                    <p className="text-red-500 text-xs">{errors.full_name}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="phone" className="text-[#A3A3A3]">Teléfono</Label>
                  <Input
                    id="phone"
                    name="phone"
                    type="tel"
                    placeholder="+52 55 1234 5678"
                    value={formData.phone}
                    onChange={handleChange}
                    className="bg-[#0A0A0A] border-[#262626] text-white rounded-xl h-12"
                    data-testid="input-phone"
                  />
                  {errors.phone && (
                    <p className="text-red-500 text-xs">{errors.phone}</p>
                  )}
                </div>
              </>
            )}

            <div className="space-y-2">
              <Label htmlFor="email" className="text-[#A3A3A3]">Email</Label>
              <Input
                id="email"
                name="email"
                type="email"
                placeholder="tu@email.com"
                value={formData.email}
                onChange={handleChange}
                className="bg-[#0A0A0A] border-[#262626] text-white rounded-xl h-12"
                data-testid="input-email"
              />
              {errors.email && (
                <p className="text-red-500 text-xs">{errors.email}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="password" className="text-[#A3A3A3]">Contraseña</Label>
              <div className="relative">
                <Input
                  id="password"
                  name="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="••••••••"
                  value={formData.password}
                  onChange={handleChange}
                  className="bg-[#0A0A0A] border-[#262626] text-white rounded-xl h-12 pr-10"
                  data-testid="input-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-[#A3A3A3] hover:text-white"
                >
                  {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                </button>
              </div>
              {errors.password && (
                <p className="text-red-500 text-xs">{errors.password}</p>
              )}
            </div>

            {!isLogin && (
              <div className="space-y-2">
                <Label htmlFor="confirm_password" className="text-[#A3A3A3]">Confirmar Contraseña</Label>
                <div className="relative">
                  <Input
                    id="confirm_password"
                    name="confirm_password"
                    type={showConfirmPassword ? "text" : "password"}
                    placeholder="••••••••"
                    value={formData.confirm_password}
                    onChange={handleChange}
                    className="bg-[#0A0A0A] border-[#262626] text-white rounded-xl h-12 pr-10"
                    data-testid="input-confirm-password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-[#A3A3A3] hover:text-white"
                  >
                    {showConfirmPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                  </button>
                </div>
                {errors.confirm_password && (
                  <p className="text-red-500 text-xs">{errors.confirm_password}</p>
                )}
              </div>
            )}

            <Button
              type="submit"
              disabled={isLoading}
              className="w-full bg-[#CCFF00] text-black font-bold rounded-full h-12 hover:bg-[#B3E600] transition-all"
              data-testid="auth-submit-btn"
            >
              {isLoading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                isLogin ? "Iniciar Sesión" : "Crear Cuenta"
              )}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-[#A3A3A3] text-sm">
              {isLogin ? "¿No tienes cuenta?" : "¿Ya tienes cuenta?"}
              <button
                onClick={() => {
                  setIsLogin(!isLogin);
                  setErrors({});
                }}
                className="text-[#CCFF00] ml-2 hover:underline"
                data-testid="toggle-auth-mode"
              >
                {isLogin ? "Regístrate" : "Inicia Sesión"}
              </button>
            </p>
          </div>

          <div className="mt-4 text-center">
            <button
              onClick={() => navigate("/")}
              className="text-[#A3A3A3] text-sm hover:text-white transition-colors"
            >
              ← Volver al inicio
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

// ==================== HOME PAGE ====================
function HomePage() {
  const [businesses, setBusinesses] = useState([]);
  const [banners, setBanners] = useState([]);
  const [selectedType, setSelectedType] = useState("restaurant");
  const [selectedBusiness, setSelectedBusiness] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [userLocation, setUserLocation] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [locationError, setLocationError] = useState(null);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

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
          setLocationError("No pudimos obtener tu ubicación. Mostrando todos los negocios.");
          setUserLocation({ lat: 19.4326, lng: -99.1332 });
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
      );
    } else {
      setLocationError("Tu navegador no soporta geolocalización.");
      setUserLocation({ lat: 19.4326, lng: -99.1332 });
    }
  }, []);

  const seedData = useCallback(async () => {
    try {
      await axios.post(`${API}/seed`);
    } catch (error) {
      console.error("Error seeding data:", error);
    }
  }, []);

  const fetchBanners = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/banners`);
      setBanners(response.data);
    } catch (error) {
      console.error("Error fetching banners:", error);
    }
  }, []);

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
      toast.error("Error al cargar los negocios");
    } finally {
      setIsLoading(false);
    }
  }, [selectedType, userLocation]);

  useEffect(() => {
    seedData();
    fetchBanners();
  }, [seedData, fetchBanners]);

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
              
              <div className="flex items-center gap-4">
                {userLocation && (
                  <div className="hidden sm:flex items-center gap-2 text-sm text-[#A3A3A3]">
                    <Navigation className="w-4 h-4 text-[#CCFF00]" />
                    <span>Ubicación activa</span>
                  </div>
                )}
                
                {user ? (
                  <div className="flex items-center gap-3">
                    {user.is_admin && (
                      <Button
                        onClick={() => navigate("/admin")}
                        variant="outline"
                        className="border-[#CCFF00]/50 text-[#CCFF00] hover:bg-[#CCFF00]/10 rounded-full"
                        data-testid="admin-panel-btn"
                      >
                        <Settings className="w-4 h-4 mr-2" />
                        Admin
                      </Button>
                    )}
                    <Button
                      onClick={logout}
                      variant="ghost"
                      className="text-[#A3A3A3] hover:text-white"
                      data-testid="logout-btn"
                    >
                      <LogOut className="w-4 h-4" />
                    </Button>
                  </div>
                ) : (
                  <Button
                    onClick={() => navigate("/login")}
                    className="bg-[#CCFF00] text-black font-bold rounded-full hover:bg-[#B3E600]"
                    data-testid="login-btn"
                  >
                    <User className="w-4 h-4 mr-2" />
                    Ingresar
                  </Button>
                )}
              </div>
            </div>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Banner Carousel */}
          <section className="mb-10 animate-fade-in" data-testid="banner-section">
            {banners.length > 0 ? (
              <Carousel opts={{ align: "start", loop: true }} className="w-full">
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
                <CarouselPrevious className="left-4 bg-black/50 border-white/20 text-white hover:bg-black/70" />
                <CarouselNext className="right-4 bg-black/50 border-white/20 text-white hover:bg-black/70" />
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
              
              <Select value={selectedType} onValueChange={setSelectedType}>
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

// ==================== BUSINESS CARD ====================
function BusinessCard({ business, onViewMore, index, TypeIcon }) {
  return (
    <Card
      className="glass card-hover rounded-3xl overflow-hidden opacity-0 animate-slide-up"
      style={{ animationDelay: `${index * 0.1}s`, animationFillMode: 'forwards' }}
      data-testid={`business-card-${business.id}`}
    >
      <CardContent className="p-0">
        <div className="p-6">
          <div className="flex items-start justify-between mb-4">
            <div className="w-16 h-16 rounded-2xl overflow-hidden bg-[#171717] flex-shrink-0">
              <img src={business.logo} alt={business.name} className="w-full h-full object-cover" />
            </div>
            <div className="flex items-center gap-1 bg-[#171717] px-2 py-1 rounded-full">
              <Star className="w-3.5 h-3.5 text-[#CCFF00] fill-[#CCFF00]" />
              <span className="text-sm font-medium text-white">{business.rating}</span>
            </div>
          </div>

          <div className="mb-4">
            <div className="flex items-center gap-2 mb-1">
              <TypeIcon className="w-4 h-4 text-[#CCFF00]" />
              <span className="text-xs text-[#A3A3A3] uppercase tracking-wide">
                {businessTypes.find(t => t.value === business.type)?.label}
              </span>
            </div>
            <h3 className="text-lg font-bold text-white mb-2 line-clamp-1">{business.name}</h3>
            <p className="text-sm text-[#A3A3A3] line-clamp-2">{business.description}</p>
          </div>

          {business.distance !== undefined && (
            <div className="flex items-center gap-1 text-sm text-[#A3A3A3] mb-4">
              <Navigation className="w-3.5 h-3.5 text-[#CCFF00]" />
              <span>{business.distance} km de distancia</span>
            </div>
          )}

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

// ==================== BUSINESS MODAL ====================
function BusinessModal({ business, isOpen, onClose, TypeIcon }) {
  if (!business) return null;

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="glass border-white/10 rounded-3xl max-w-2xl max-h-[90vh] overflow-y-auto" data-testid="business-modal">
        <DialogHeader>
          <div className="flex items-center gap-2 text-[#CCFF00] text-sm mb-2">
            <TypeIcon className="w-4 h-4" />
            <span className="uppercase tracking-wide">
              {businessTypes.find(t => t.value === business.type)?.label}
            </span>
          </div>
          <DialogTitle className="text-2xl font-bold text-white">{business.name}</DialogTitle>
          <DialogDescription className="text-[#A3A3A3]">{business.description}</DialogDescription>
        </DialogHeader>

        {business.images && business.images.length > 0 && (
          <div className="mt-4">
            <Carousel className="w-full">
              <CarouselContent>
                {business.images.map((image, index) => (
                  <CarouselItem key={index}>
                    <div className="h-48 sm:h-64 rounded-2xl overflow-hidden">
                      <img src={image} alt={`${business.name} - Imagen ${index + 1}`} className="w-full h-full object-cover" />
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

        <div className="mt-6 space-y-4">
          <div className="flex items-center gap-1 bg-[#171717] px-3 py-1.5 rounded-full w-fit">
            <Star className="w-4 h-4 text-[#CCFF00] fill-[#CCFF00]" />
            <span className="font-medium text-white">{business.rating}</span>
            <span className="text-[#A3A3A3] text-sm">/ 5.0</span>
          </div>

          <div className="grid gap-4">
            <InfoRow icon={MapPin} label="Dirección" value={business.address} />
            <InfoRow icon={Phone} label="Teléfono" value={business.phone} isLink href={`tel:${business.phone}`} />
            <InfoRow icon={Clock} label="Horario" value={business.hours} />
            {business.website && (
              <InfoRow icon={Globe} label="Sitio web" value={business.website} isLink href={business.website} external />
            )}
            {business.distance !== undefined && (
              <InfoRow icon={Navigation} label="Distancia" value={`${business.distance} km desde tu ubicación`} />
            )}
          </div>
        </div>

        <div className="mt-6 flex gap-3">
          <Button variant="outline" onClick={onClose} className="flex-1 border-[#262626] text-white hover:bg-[#171717] rounded-full">
            Cerrar
          </Button>
          {business.phone && (
            <Button asChild className="flex-1 bg-[#CCFF00] text-black font-bold rounded-full hover:bg-[#B3E600]">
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

function InfoRow({ icon: Icon, label, value, isLink, href, external }) {
  return (
    <div className="flex items-start gap-3 p-4 rounded-2xl bg-[#0A0A0A] border border-[#262626]">
      <Icon className="w-5 h-5 text-[#CCFF00] flex-shrink-0 mt-0.5" />
      <div>
        <p className="text-sm text-[#A3A3A3] mb-1">{label}</p>
        {isLink ? (
          <a href={href} target={external ? "_blank" : undefined} rel={external ? "noopener noreferrer" : undefined}
            className="text-white hover:text-[#CCFF00] transition-colors">
            {value}
          </a>
        ) : (
          <p className="text-white">{value}</p>
        )}
      </div>
    </div>
  );
}

// ==================== ADMIN PANEL ====================
function AdminPanel() {
  const { user, token, logout } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [businesses, setBusinesses] = useState([]);
  const [banners, setBanners] = useState([]);
  const [users, setUsers] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("dashboard");

  // Modal states
  const [businessModal, setBusinessModal] = useState({ open: false, mode: "create", data: null });
  const [bannerModal, setBannerModal] = useState({ open: false, mode: "create", data: null });
  const [deleteModal, setDeleteModal] = useState({ open: false, type: null, id: null, name: "" });

  const headers = { Authorization: `Bearer ${token}` };

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [statsRes, businessesRes, bannersRes, usersRes] = await Promise.all([
        axios.get(`${API}/admin/stats`, { headers }),
        axios.get(`${API}/businesses`, { headers }),
        axios.get(`${API}/admin/banners`, { headers }),
        axios.get(`${API}/admin/users`, { headers })
      ]);
      setStats(statsRes.data);
      setBusinesses(businessesRes.data);
      setBanners(bannersRes.data);
      setUsers(usersRes.data);
    } catch (error) {
      toast.error("Error al cargar datos");
    } finally {
      setIsLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleDeleteConfirm = async () => {
    try {
      const endpoint = deleteModal.type === "business" 
        ? `/admin/businesses/${deleteModal.id}`
        : `/admin/banners/${deleteModal.id}`;
      
      await axios.delete(`${API}${endpoint}`, { headers });
      toast.success(`${deleteModal.type === "business" ? "Negocio" : "Banner"} eliminado`);
      fetchData();
    } catch (error) {
      toast.error("Error al eliminar");
    } finally {
      setDeleteModal({ open: false, type: null, id: null, name: "" });
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-[#CCFF00] animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#050505]">
      <div className="hero-glow fixed inset-0 pointer-events-none z-0" />
      
      {/* Admin Header */}
      <header className="sticky top-0 z-50 glass border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <button onClick={() => navigate("/")} className="text-[#A3A3A3] hover:text-white">
                <ChevronLeft className="w-5 h-5" />
              </button>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-[#CCFF00] flex items-center justify-center">
                  <Settings className="w-5 h-5 text-black" />
                </div>
                <div>
                  <h1 className="text-xl font-bold text-white">Panel de Administración</h1>
                  <p className="text-xs text-[#A3A3A3]">{user?.full_name}</p>
                </div>
              </div>
            </div>
            
            <Button onClick={logout} variant="ghost" className="text-[#A3A3A3] hover:text-white" data-testid="admin-logout-btn">
              <LogOut className="w-4 h-4 mr-2" />
              Salir
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="bg-[#0A0A0A] border border-[#262626] rounded-xl p-1">
            <TabsTrigger value="dashboard" className="rounded-lg data-[state=active]:bg-[#CCFF00] data-[state=active]:text-black">
              <BarChart3 className="w-4 h-4 mr-2" />
              Dashboard
            </TabsTrigger>
            <TabsTrigger value="businesses" className="rounded-lg data-[state=active]:bg-[#CCFF00] data-[state=active]:text-black">
              <Store className="w-4 h-4 mr-2" />
              Negocios
            </TabsTrigger>
            <TabsTrigger value="banners" className="rounded-lg data-[state=active]:bg-[#CCFF00] data-[state=active]:text-black">
              <Image className="w-4 h-4 mr-2" />
              Banners
            </TabsTrigger>
            <TabsTrigger value="users" className="rounded-lg data-[state=active]:bg-[#CCFF00] data-[state=active]:text-black">
              <Users className="w-4 h-4 mr-2" />
              Usuarios
            </TabsTrigger>
          </TabsList>

          {/* Dashboard Tab */}
          <TabsContent value="dashboard" className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <StatCard title="Negocios" value={stats?.total_businesses || 0} icon={Store} />
              <StatCard title="Banners Activos" value={stats?.active_banners || 0} icon={Image} />
              <StatCard title="Usuarios" value={stats?.total_users || 0} icon={Users} />
              <StatCard title="Total Banners" value={stats?.total_banners || 0} icon={Image} />
            </div>

            {stats?.business_by_type && (
              <Card className="glass border-white/10 rounded-2xl">
                <CardHeader>
                  <CardTitle className="text-white">Negocios por Tipo</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                    {businessTypes.map(type => {
                      const Icon = type.icon;
                      return (
                        <div key={type.value} className="p-4 rounded-xl bg-[#0A0A0A] border border-[#262626]">
                          <Icon className="w-6 h-6 text-[#CCFF00] mb-2" />
                          <p className="text-2xl font-bold text-white">{stats.business_by_type[type.value] || 0}</p>
                          <p className="text-sm text-[#A3A3A3]">{type.label}</p>
                        </div>
                      );
                    })}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Businesses Tab */}
          <TabsContent value="businesses" className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-bold text-white">Negocios ({businesses.length})</h2>
              <Button
                onClick={() => setBusinessModal({ open: true, mode: "create", data: null })}
                className="bg-[#CCFF00] text-black font-bold rounded-full hover:bg-[#B3E600]"
                data-testid="add-business-btn"
              >
                <Plus className="w-4 h-4 mr-2" />
                Agregar Negocio
              </Button>
            </div>

            <div className="grid gap-4">
              {businesses.map(business => (
                <Card key={business.id} className="glass border-white/10 rounded-2xl">
                  <CardContent className="p-4">
                    <div className="flex items-center gap-4">
                      <img src={business.logo} alt={business.name} className="w-16 h-16 rounded-xl object-cover" />
                      <div className="flex-1">
                        <h3 className="font-bold text-white">{business.name}</h3>
                        <p className="text-sm text-[#A3A3A3]">{business.type} • {business.address}</p>
                      </div>
                      <div className="flex gap-2">
                        <Button
                          size="icon"
                          variant="ghost"
                          onClick={() => setBusinessModal({ open: true, mode: "edit", data: business })}
                          className="text-[#A3A3A3] hover:text-[#CCFF00]"
                          data-testid={`edit-business-${business.id}`}
                        >
                          <Pencil className="w-4 h-4" />
                        </Button>
                        <Button
                          size="icon"
                          variant="ghost"
                          onClick={() => setDeleteModal({ open: true, type: "business", id: business.id, name: business.name })}
                          className="text-[#A3A3A3] hover:text-red-500"
                          data-testid={`delete-business-${business.id}`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Banners Tab */}
          <TabsContent value="banners" className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-bold text-white">Banners ({banners.length})</h2>
              <Button
                onClick={() => setBannerModal({ open: true, mode: "create", data: null })}
                className="bg-[#CCFF00] text-black font-bold rounded-full hover:bg-[#B3E600]"
                data-testid="add-banner-btn"
              >
                <Plus className="w-4 h-4 mr-2" />
                Agregar Banner
              </Button>
            </div>

            <div className="grid gap-4">
              {banners.map(banner => (
                <Card key={banner.id} className="glass border-white/10 rounded-2xl">
                  <CardContent className="p-4">
                    <div className="flex items-center gap-4">
                      <img src={banner.image} alt={banner.title} className="w-32 h-20 rounded-xl object-cover" />
                      <div className="flex-1">
                        <h3 className="font-bold text-white">{banner.title}</h3>
                        <p className="text-sm text-[#A3A3A3]">Orden: {banner.order}</p>
                      </div>
                      <div className={`px-3 py-1 rounded-full text-xs font-medium ${banner.active ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                        {banner.active ? 'Activo' : 'Inactivo'}
                      </div>
                      <div className="flex gap-2">
                        <Button
                          size="icon"
                          variant="ghost"
                          onClick={() => setBannerModal({ open: true, mode: "edit", data: banner })}
                          className="text-[#A3A3A3] hover:text-[#CCFF00]"
                          data-testid={`edit-banner-${banner.id}`}
                        >
                          <Pencil className="w-4 h-4" />
                        </Button>
                        <Button
                          size="icon"
                          variant="ghost"
                          onClick={() => setDeleteModal({ open: true, type: "banner", id: banner.id, name: banner.title })}
                          className="text-[#A3A3A3] hover:text-red-500"
                          data-testid={`delete-banner-${banner.id}`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Users Tab */}
          <TabsContent value="users" className="space-y-6">
            <h2 className="text-xl font-bold text-white">Usuarios ({users.length})</h2>
            <div className="grid gap-4">
              {users.map(u => (
                <Card key={u.id} className="glass border-white/10 rounded-2xl">
                  <CardContent className="p-4">
                    <div className="flex items-center gap-4">
                      <div className="w-12 h-12 rounded-full bg-[#171717] flex items-center justify-center">
                        <User className="w-6 h-6 text-[#CCFF00]" />
                      </div>
                      <div className="flex-1">
                        <h3 className="font-bold text-white">{u.full_name}</h3>
                        <p className="text-sm text-[#A3A3A3]">{u.email} • {u.phone}</p>
                      </div>
                      {u.is_admin && (
                        <div className="px-3 py-1 rounded-full text-xs font-medium bg-[#CCFF00]/20 text-[#CCFF00]">
                          Admin
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </main>

      {/* Business Modal */}
      <BusinessFormModal
        isOpen={businessModal.open}
        onClose={() => setBusinessModal({ open: false, mode: "create", data: null })}
        mode={businessModal.mode}
        data={businessModal.data}
        token={token}
        onSuccess={fetchData}
      />

      {/* Banner Modal */}
      <BannerFormModal
        isOpen={bannerModal.open}
        onClose={() => setBannerModal({ open: false, mode: "create", data: null })}
        mode={bannerModal.mode}
        data={bannerModal.data}
        token={token}
        onSuccess={fetchData}
      />

      {/* Delete Confirmation Modal */}
      <Dialog open={deleteModal.open} onOpenChange={(open) => !open && setDeleteModal({ ...deleteModal, open: false })}>
        <DialogContent className="glass border-white/10 rounded-2xl">
          <DialogHeader>
            <DialogTitle className="text-white">Confirmar Eliminación</DialogTitle>
            <DialogDescription className="text-[#A3A3A3]">
              ¿Estás seguro de eliminar "{deleteModal.name}"? Esta acción no se puede deshacer.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter className="flex gap-3">
            <Button variant="outline" onClick={() => setDeleteModal({ ...deleteModal, open: false })} className="border-[#262626] text-white">
              Cancelar
            </Button>
            <Button onClick={handleDeleteConfirm} className="bg-red-500 text-white hover:bg-red-600">
              Eliminar
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}

function StatCard({ title, value, icon: Icon }) {
  return (
    <Card className="glass border-white/10 rounded-2xl">
      <CardContent className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-[#A3A3A3]">{title}</p>
            <p className="text-3xl font-bold text-white mt-1">{value}</p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-[#CCFF00]/10 flex items-center justify-center">
            <Icon className="w-6 h-6 text-[#CCFF00]" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

// ==================== FORM MODALS ====================
function BusinessFormModal({ isOpen, onClose, mode, data, token, onSuccess }) {
  const [formData, setFormData] = useState({
    name: "", type: "restaurant", description: "", logo: "", address: "",
    phone: "", hours: "", latitude: 19.4326, longitude: -99.1332, rating: 4.5,
    images: [], website: ""
  });
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (data && mode === "edit") {
      setFormData({
        name: data.name || "",
        type: data.type || "restaurant",
        description: data.description || "",
        logo: data.logo || "",
        address: data.address || "",
        phone: data.phone || "",
        hours: data.hours || "",
        latitude: data.latitude || 19.4326,
        longitude: data.longitude || -99.1332,
        rating: data.rating || 4.5,
        images: data.images || [],
        website: data.website || ""
      });
    } else {
      setFormData({
        name: "", type: "restaurant", description: "", logo: "", address: "",
        phone: "", hours: "", latitude: 19.4326, longitude: -99.1332, rating: 4.5,
        images: [], website: ""
      });
    }
  }, [data, mode, isOpen]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const endpoint = mode === "create" 
        ? "/admin/businesses"
        : `/admin/businesses/${data.id}`;
      const method = mode === "create" ? "post" : "put";

      await axios[method](`${API}${endpoint}`, formData, {
        headers: { Authorization: `Bearer ${token}` }
      });

      toast.success(mode === "create" ? "Negocio creado" : "Negocio actualizado");
      onSuccess();
      onClose();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Error al guardar");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="glass border-white/10 rounded-2xl max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-white">
            {mode === "create" ? "Agregar Negocio" : "Editar Negocio"}
          </DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Nombre</Label>
              <Input
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
                required
              />
            </div>
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Tipo</Label>
              <Select value={formData.type} onValueChange={(v) => setFormData({ ...formData, type: v })}>
                <SelectTrigger className="bg-[#0A0A0A] border-[#262626] text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-[#0A0A0A] border-[#262626]">
                  {businessTypes.map(type => (
                    <SelectItem key={type.value} value={type.value} className="text-white">
                      {type.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="space-y-2">
            <Label className="text-[#A3A3A3]">Descripción</Label>
            <Textarea
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="bg-[#0A0A0A] border-[#262626] text-white min-h-[80px]"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Logo URL</Label>
              <Input
                value={formData.logo}
                onChange={(e) => setFormData({ ...formData, logo: e.target.value })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
                required
              />
            </div>
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Website</Label>
              <Input
                value={formData.website}
                onChange={(e) => setFormData({ ...formData, website: e.target.value })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
              />
            </div>
          </div>

          <div className="space-y-2">
            <Label className="text-[#A3A3A3]">Dirección</Label>
            <Input
              value={formData.address}
              onChange={(e) => setFormData({ ...formData, address: e.target.value })}
              className="bg-[#0A0A0A] border-[#262626] text-white"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Teléfono</Label>
              <Input
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
                required
              />
            </div>
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Horario</Label>
              <Input
                value={formData.hours}
                onChange={(e) => setFormData({ ...formData, hours: e.target.value })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
                required
              />
            </div>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Latitud</Label>
              <Input
                type="number"
                step="any"
                value={formData.latitude}
                onChange={(e) => setFormData({ ...formData, latitude: parseFloat(e.target.value) })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
                required
              />
            </div>
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Longitud</Label>
              <Input
                type="number"
                step="any"
                value={formData.longitude}
                onChange={(e) => setFormData({ ...formData, longitude: parseFloat(e.target.value) })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
                required
              />
            </div>
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Rating</Label>
              <Input
                type="number"
                step="0.1"
                min="0"
                max="5"
                value={formData.rating}
                onChange={(e) => setFormData({ ...formData, rating: parseFloat(e.target.value) })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
              />
            </div>
          </div>

          <DialogFooter className="flex gap-3 pt-4">
            <Button type="button" variant="outline" onClick={onClose} className="border-[#262626] text-white">
              Cancelar
            </Button>
            <Button type="submit" disabled={isLoading} className="bg-[#CCFF00] text-black font-bold hover:bg-[#B3E600]">
              {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : (mode === "create" ? "Crear" : "Guardar")}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

function BannerFormModal({ isOpen, onClose, mode, data, token, onSuccess }) {
  const [formData, setFormData] = useState({
    image: "", title: "", link: "", active: true, order: 0
  });
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (data && mode === "edit") {
      setFormData({
        image: data.image || "",
        title: data.title || "",
        link: data.link || "",
        active: data.active ?? true,
        order: data.order || 0
      });
    } else {
      setFormData({ image: "", title: "", link: "", active: true, order: 0 });
    }
  }, [data, mode, isOpen]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const endpoint = mode === "create" 
        ? "/admin/banners"
        : `/admin/banners/${data.id}`;
      const method = mode === "create" ? "post" : "put";

      await axios[method](`${API}${endpoint}`, formData, {
        headers: { Authorization: `Bearer ${token}` }
      });

      toast.success(mode === "create" ? "Banner creado" : "Banner actualizado");
      onSuccess();
      onClose();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Error al guardar");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="glass border-white/10 rounded-2xl">
        <DialogHeader>
          <DialogTitle className="text-white">
            {mode === "create" ? "Agregar Banner" : "Editar Banner"}
          </DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label className="text-[#A3A3A3]">Título</Label>
            <Input
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              className="bg-[#0A0A0A] border-[#262626] text-white"
              required
            />
          </div>

          <div className="space-y-2">
            <Label className="text-[#A3A3A3]">URL de Imagen</Label>
            <Input
              value={formData.image}
              onChange={(e) => setFormData({ ...formData, image: e.target.value })}
              className="bg-[#0A0A0A] border-[#262626] text-white"
              required
            />
          </div>

          <div className="space-y-2">
            <Label className="text-[#A3A3A3]">Link (opcional)</Label>
            <Input
              value={formData.link}
              onChange={(e) => setFormData({ ...formData, link: e.target.value })}
              className="bg-[#0A0A0A] border-[#262626] text-white"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Orden</Label>
              <Input
                type="number"
                value={formData.order}
                onChange={(e) => setFormData({ ...formData, order: parseInt(e.target.value) })}
                className="bg-[#0A0A0A] border-[#262626] text-white"
              />
            </div>
            <div className="space-y-2">
              <Label className="text-[#A3A3A3]">Estado</Label>
              <div className="flex items-center gap-3 h-10">
                <Switch
                  checked={formData.active}
                  onCheckedChange={(checked) => setFormData({ ...formData, active: checked })}
                />
                <span className="text-white text-sm">{formData.active ? "Activo" : "Inactivo"}</span>
              </div>
            </div>
          </div>

          <DialogFooter className="flex gap-3 pt-4">
            <Button type="button" variant="outline" onClick={onClose} className="border-[#262626] text-white">
              Cancelar
            </Button>
            <Button type="submit" disabled={isLoading} className="bg-[#CCFF00] text-black font-bold hover:bg-[#B3E600]">
              {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : (mode === "create" ? "Crear" : "Guardar")}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

export default App;
