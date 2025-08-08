import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { 
  Brain, 
  Zap, 
  Shield, 
  Users, 
  BookOpen, 
  Search, 
  Sparkles, 
  ArrowRight,
  Play,
  Pause,
  Volume2,
  VolumeX
} from 'lucide-react';
import FloatingParticles from '@/components/ui/FloatingParticles';

const HomePage: React.FC = () => {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [isPlaying, setIsPlaying] = useState(true);
  const [isMuted, setIsMuted] = useState(false);
  const [currentFeature, setCurrentFeature] = useState(0);
  const [isHovered, setIsHovered] = useState(false);

  const features = [
    {
      icon: <Brain className="w-8 h-8" />,
      title: "IA Inteligente",
      description: "Sistema avançado de inteligência artificial baseado em GPT-4",
      color: "from-blue-500 to-cyan-500"
    },
    {
      icon: <Search className="w-8 h-8" />,
      title: "Busca na Web",
      description: "Informações atualizadas em tempo real da internet",
      color: "from-green-500 to-emerald-500"
    },
    {
      icon: <BookOpen className="w-8 h-8" />,
      title: "Base de Conhecimento",
      description: "Acesso a toda documentação do MTI e UGGOV",
      color: "from-purple-500 to-pink-500"
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: "Segurança Total",
      description: "Autenticação via MT Login com criptografia avançada",
      color: "from-red-500 to-orange-500"
    }
  ];

  useEffect(() => {
    if (user) {
      navigate('/chat');
      return;
    }

    const interval = setInterval(() => {
      if (isPlaying) {
        setCurrentFeature((prev) => (prev + 1) % features.length);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [user, navigate, isPlaying, features.length]);

  const handleLogin = async () => {
    try {
      await login();
    } catch (error) {
      console.error('❌ Erro no login:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-purple-900 relative overflow-hidden">
      {/* Animated Background */}
      <div className="absolute inset-0">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/20 to-purple-600/20 animate-pulse"></div>
        <FloatingParticles />
      </div>

      {/* Floating Elements */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-20 left-20 w-32 h-32 bg-blue-500/10 rounded-full blur-xl animate-bounce"></div>
        <div className="absolute top-40 right-32 w-24 h-24 bg-purple-500/10 rounded-full blur-xl animate-bounce" style={{ animationDelay: '1s' }}></div>
        <div className="absolute bottom-32 left-32 w-40 h-40 bg-cyan-500/10 rounded-full blur-xl animate-bounce" style={{ animationDelay: '2s' }}></div>
      </div>

      {/* Main Content */}
      <div className="relative z-10 min-h-screen flex flex-col">
        {/* Header */}
        <header className="flex items-center justify-between p-6">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg animate-glow">
              <Brain className="w-7 h-7 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">GovTech IA</h1>
              <p className="text-blue-300 text-sm">Sistema Inteligente MTI</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className="p-2 bg-white/10 rounded-lg hover:bg-white/20 transition-colors hover-lift"
            >
              {isPlaying ? <Pause className="w-5 h-5 text-white" /> : <Play className="w-5 h-5 text-white" />}
            </button>
            <button
              onClick={() => setIsMuted(!isMuted)}
              className="p-2 bg-white/10 rounded-lg hover:bg-white/20 transition-colors hover-lift"
            >
              {isMuted ? <VolumeX className="w-5 h-5 text-white" /> : <Volume2 className="w-5 h-5 text-white" />}
            </button>
          </div>
        </header>

        {/* Hero Section */}
        <main className="flex-1 flex items-center justify-center px-6">
          <div className="max-w-6xl mx-auto text-center">
            {/* Main Title */}
            <div className="mb-8 animate-slide-in-top">
              <h1 className="text-6xl md:text-8xl font-bold text-white mb-6 leading-tight">
                <span className="bg-gradient-to-r from-blue-400 via-purple-400 to-cyan-400 bg-clip-text text-transparent animate-glow">
                  GovTech IA
                </span>
              </h1>
              <p className="text-xl md:text-2xl text-gray-300 max-w-3xl mx-auto leading-relaxed">
                Revolucione sua experiência com a inteligência artificial mais avançada do 
                <span className="text-blue-400 font-semibold"> Governo de Mato Grosso</span>
              </p>
            </div>

            {/* Feature Showcase */}
            <div className="mb-12 animate-slide-in-bottom">
              <div className="glass rounded-2xl p-8 hover-lift">
                <div className="flex items-center justify-center mb-6">
                  <div className={`w-16 h-16 bg-gradient-to-r ${features[currentFeature].color} rounded-2xl flex items-center justify-center shadow-lg transform transition-all duration-500 ${isHovered ? 'scale-110 rotate-12' : 'scale-100 rotate-0'} animate-glow`}>
                    <div className="text-white">
                      {features[currentFeature].icon}
                    </div>
                  </div>
                </div>
                <h3 className="text-2xl font-bold text-white mb-3">
                  {features[currentFeature].title}
                </h3>
                <p className="text-gray-300 text-lg">
                  {features[currentFeature].description}
                </p>
                
                {/* Feature Indicators */}
                <div className="flex justify-center space-x-2 mt-6">
                  {features.map((_, index) => (
                    <div
                      key={index}
                      className={`w-3 h-3 rounded-full transition-all duration-300 ${
                        index === currentFeature 
                          ? 'bg-blue-400 scale-125 animate-pulse-glow' 
                          : 'bg-white/30'
                      }`}
                    />
                  ))}
                </div>
              </div>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-12">
              <div className="glass rounded-xl p-6 hover-lift">
                <div className="text-3xl font-bold text-blue-400 mb-2">99.9%</div>
                <div className="text-gray-300">Precisão</div>
              </div>
              <div className="glass rounded-xl p-6 hover-lift">
                <div className="text-3xl font-bold text-purple-400 mb-2">24/7</div>
                <div className="text-gray-300">Disponível</div>
              </div>
              <div className="glass rounded-xl p-6 hover-lift">
                <div className="text-3xl font-bold text-cyan-400 mb-2">1000+</div>
                <div className="text-gray-300">Documentos</div>
              </div>
              <div className="glass rounded-xl p-6 hover-lift">
                <div className="text-3xl font-bold text-green-400 mb-2">∞</div>
                <div className="text-gray-300">Possibilidades</div>
              </div>
            </div>

            {/* CTA Button */}
            <div className="mb-8">
              <button
                onClick={handleLogin}
                onMouseEnter={() => setIsHovered(true)}
                onMouseLeave={() => setIsHovered(false)}
                className="group relative inline-flex items-center px-8 py-4 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold text-lg rounded-2xl hover:from-blue-700 hover:to-purple-700 transition-all duration-300 transform hover:scale-105 shadow-2xl hover:shadow-blue-500/25 animate-glow"
              >
                <Sparkles className="w-6 h-6 mr-3 group-hover:animate-spin" />
                Começar Agora
                <ArrowRight className="w-5 h-5 ml-3 group-hover:translate-x-1 transition-transform" />
                
                {/* Button Glow Effect */}
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl blur-xl opacity-50 group-hover:opacity-75 transition-opacity"></div>
              </button>
            </div>

            {/* Additional Info */}
            <div className="text-gray-400 text-sm">
              <p>🔐 Autenticação segura via MT Login</p>
              <p>⚡ Respostas instantâneas com IA avançada</p>
              <p>🌐 Informações sempre atualizadas</p>
            </div>
          </div>
        </main>

        {/* Footer */}
        <footer className="p-6 text-center">
          <div className="flex items-center justify-center space-x-6 text-gray-400 text-sm">
            <div className="flex items-center space-x-2">
              <Shield className="w-4 h-4" />
              <span>Segurança Total</span>
            </div>
            <div className="flex items-center space-x-2">
              <Users className="w-4 h-4" />
              <span>Governo de MT</span>
            </div>
            <div className="flex items-center space-x-2">
              <Zap className="w-4 h-4" />
              <span>Powered by AI</span>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
};

export default HomePage; 