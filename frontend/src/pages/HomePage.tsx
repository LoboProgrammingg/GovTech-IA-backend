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
  VolumeX,
  Clock,
  FileText,
  Target,
  TrendingUp,
  CheckCircle,
  Lightbulb,
  BarChart3,
  Globe,
  Star,
  Award,
  Rocket,
  Code,
  Database,
  Lock,
  Eye,
  MessageSquare,
  Smartphone,
  Monitor
} from 'lucide-react';
import FloatingParticles from '@/components/ui/FloatingParticles';

const HomePage: React.FC = () => {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [isPlaying, setIsPlaying] = useState(true);
  const [isMuted, setIsMuted] = useState(false);
  const [currentFeature, setCurrentFeature] = useState(0);
  const [isHovered, setIsHovered] = useState(false);
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });

  const features = [
    {
      icon: <Brain className="w-8 h-8" />,
      title: "Assistente IA Inteligente",
      description: "Acesso rápido a informações da documentação MTI e UGGOV com respostas precisas e contextualizadas",
      color: "from-blue-500 to-cyan-500",
      benefits: ["Respostas em segundos", "Contexto completo", "Informações atualizadas"]
    },
    {
      icon: <Search className="w-8 h-8" />,
      title: "Busca Inteligente",
      description: "Encontre documentos, processos e informações específicas sem perder tempo navegando",
      color: "from-green-500 to-emerald-500",
      benefits: ["Busca semântica", "Resultados relevantes", "Economia de tempo"]
    },
    {
      icon: <BookOpen className="w-8 h-8" />,
      title: "Base de Conhecimento MTI",
      description: "Acesso centralizado a toda documentação oficial, estatutos, regimentos e procedimentos",
      color: "from-purple-500 to-pink-500",
      benefits: ["Documentação unificada", "Fonte confiável", "Acesso 24/7"]
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: "Segurança Governamental",
      description: "Autenticação via MT Login com criptografia avançada e controle de acesso",
      color: "from-red-500 to-orange-500",
      benefits: ["Login único MT", "Dados protegidos", "Auditoria completa"]
    }
  ];

  const capabilities = [
    {
      icon: <MessageSquare className="w-6 h-6" />,
      title: "Chat Inteligente",
      description: "Conversas naturais com IA especializada em documentação governamental"
    },
    {
      icon: <Database className="w-6 h-6" />,
      title: "Base de Dados",
      description: "Documentação oficial da MTI e UGGOV organizada e indexada"
    },
    {
      icon: <Eye className="w-6 h-6" />,
      title: "Visualização",
      description: "Interface moderna e responsiva para melhor experiência"
    },
    {
      icon: <Lock className="w-6 h-6" />,
      title: "Segurança",
      description: "Autenticação segura via MT Login do Governo de MT"
    }
  ];

  const useCases = [
    {
      icon: <Users className="w-5 h-5" />,
      title: "Servidores Públicos",
      description: "Consultas rápidas sobre procedimentos, prazos e documentação"
    },
    {
      icon: <BarChart3 className="w-5 h-5" />,
      title: "Gestores",
      description: "Análise de dados e relatórios para tomada de decisão"
    },
    {
      icon: <Lightbulb className="w-5 h-5" />,
      title: "Analistas",
      description: "Pesquisa avançada em documentos técnicos e normativos"
    },
    {
      icon: <Globe className="w-5 h-5" />,
      title: "Cidadãos",
      description: "Informações sobre serviços e procedimentos governamentais"
    }
  ];

  const technologies = [
    { name: "React", icon: <Code className="w-4 h-4" /> },
    { name: "FastAPI", icon: <Rocket className="w-4 h-4" /> },
    { name: "PostgreSQL", icon: <Database className="w-4 h-4" /> },
    { name: "Gemini AI", icon: <Brain className="w-4 h-4" /> },
    { name: "Keycloak", icon: <Lock className="w-4 h-4" /> },
    { name: "Docker", icon: <Monitor className="w-4 h-4" /> }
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
    }, 4000);

    const handleMouseMove = (e: MouseEvent) => {
      setMousePosition({ x: e.clientX, y: e.clientY });
    };

    window.addEventListener('mousemove', handleMouseMove);

    return () => {
      clearInterval(interval);
      window.removeEventListener('mousemove', handleMouseMove);
    };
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
              <h1 className="text-2xl font-bold text-white">IA-MARKDOWN</h1>
              <p className="text-blue-300 text-sm">Assistente IA GovTech MTI</p>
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
          <div className="max-w-7xl mx-auto text-center">
            {/* Main Title */}
            <div className="mb-8 animate-slide-in-top">
              <h1 className="text-5xl md:text-7xl font-bold text-white mb-6 leading-tight">
                <span className="bg-gradient-to-r from-blue-400 via-purple-400 to-cyan-400 bg-clip-text text-transparent animate-glow">
                  IA-MARKDOWN
                </span>
              </h1>
              <p className="text-xl md:text-2xl text-gray-300 max-w-4xl mx-auto leading-relaxed mb-4">
                O assistente de inteligência artificial que revoluciona o acesso à informação no 
                <span className="text-blue-400 font-semibold"> Governo de Mato Grosso</span>
              </p>
              <p className="text-lg text-gray-400 max-w-3xl mx-auto">
                Transforme a forma como você acessa, consulta e utiliza a documentação oficial da MTI e UGGOV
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
                <p className="text-gray-300 text-lg mb-4">
                  {features[currentFeature].description}
                </p>
                
                {/* Benefits List */}
                <div className="flex flex-wrap justify-center gap-2 mb-6">
                  {features[currentFeature].benefits.map((benefit, index) => (
                    <span key={index} className="px-3 py-1 bg-blue-500/20 text-blue-300 rounded-full text-sm">
                      {benefit}
                    </span>
                  ))}
                </div>
                
                {/* Feature Indicators */}
                <div className="flex justify-center space-x-2">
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

            {/* Capabilities Grid */}
            <div className="mb-12">
              <h3 className="text-2xl font-bold text-white mb-6">Capacidades do Sistema</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                {capabilities.map((capability, index) => (
                  <div key={index} className="glass rounded-xl p-6 hover-lift backdrop-blur-sm border border-white/10">
                    <div className="flex items-center justify-center mb-4">
                      <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center">
                        {capability.icon}
                      </div>
                    </div>
                    <div className="text-white font-semibold mb-2">{capability.title}</div>
                    <div className="text-gray-300 text-sm">{capability.description}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Use Cases */}
            <div className="mb-12">
              <h3 className="text-2xl font-bold text-white mb-6">Para Quem é Indicado</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {useCases.map((useCase, index) => (
                  <div key={index} className="glass rounded-lg p-4 text-center hover-lift">
                    <div className="w-10 h-10 bg-gradient-to-r from-green-500 to-blue-500 rounded-lg flex items-center justify-center mx-auto mb-3">
                      {useCase.icon}
                    </div>
                    <h4 className="text-white font-semibold mb-2">{useCase.title}</h4>
                    <p className="text-gray-300 text-sm">{useCase.description}</p>
                  </div>
                ))}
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
                Acessar Assistente IA
                <ArrowRight className="w-5 h-5 ml-3 group-hover:translate-x-1 transition-transform" />
                
                {/* Button Glow Effect */}
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl blur-xl opacity-50 group-hover:opacity-75 transition-opacity"></div>
              </button>
            </div>

            {/* Additional Info */}
            <div className="text-gray-400 text-sm space-y-1">
              <p>🔐 Autenticação segura via MT Login - Governo de Mato Grosso</p>
              <p>⚡ Respostas instantâneas baseadas na documentação oficial</p>
              <p>📚 Acesso a mais de 1.000 documentos da MTI e UGGOV</p>
              <p>🎯 Informações precisas e contextualizadas para sua necessidade</p>
            </div>
          </div>
        </main>

        {/* Footer */}
        <footer className="p-6 text-center">
          <div className="flex items-center justify-center space-x-6 text-gray-400 text-sm">
            <div className="flex items-center space-x-2">
              <Shield className="w-4 h-4" />
              <span>Segurança Governamental</span>
            </div>
            <div className="flex items-center space-x-2">
              <Users className="w-4 h-4" />
              <span>MTI - Governo de MT</span>
            </div>
            <div className="flex items-center space-x-2">
              <Zap className="w-4 h-4" />
              <span>Powered by GovTech AI</span>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
};

export default HomePage; 