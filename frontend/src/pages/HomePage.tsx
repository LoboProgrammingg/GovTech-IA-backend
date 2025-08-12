import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Brain, Zap, Shield, Sparkles } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';

// Hook para posição do mouse (efeito parallax)
const useMousePosition = () => {
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });

  const handleMouseMove = (event: MouseEvent) => {
    setMousePosition({
      x: event.clientX,
      y: event.clientY,
    });
  };

  useEffect(() => {
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  return mousePosition;
};

// Componente de partículas flutuantes
const FloatingParticles: React.FC = () => {
  const { x, y } = useMousePosition();
  
  return (
    <div className="absolute inset-0 pointer-events-none overflow-hidden">
      {/* Partículas reativas ao mouse */}
      <div 
        className="absolute w-2 h-2 bg-blue-400 rounded-full blur-sm animate-pulse"
        style={{
          left: `${20 + (x / 50)}%`,
          top: `${30 + (y / 50)}%`,
          transform: `translate(${x / 100}px, ${y / 100}px)`,
        }}
      />
      <div 
        className="absolute w-1 h-1 bg-white rounded-full blur-sm animate-pulse"
        style={{
          left: `${70 + (x / 60)}%`,
          top: `${60 + (y / 60)}%`,
          transform: `translate(${x / 120}px, ${y / 120}px)`,
        }}
      />
      <div 
        className="absolute w-3 h-3 bg-blue-300 rounded-full blur-sm animate-pulse"
        style={{
          left: `${40 + (x / 40)}%`,
          top: `${80 + (y / 40)}%`,
          transform: `translate(${x / 80}px, ${y / 80}px)`,
        }}
      />
      
      {/* Partículas fixas */}
      <div className="absolute top-20 left-20 w-32 h-32 bg-blue-500/10 rounded-full blur-xl animate-bounce" />
      <div className="absolute top-40 right-32 w-24 h-24 bg-blue-400/10 rounded-full blur-xl animate-bounce" style={{ animationDelay: '1s' }} />
      <div className="absolute bottom-32 left-32 w-40 h-40 bg-blue-300/10 rounded-full blur-xl animate-bounce" style={{ animationDelay: '2s' }} />
      <div className="absolute top-1/2 left-1/4 w-20 h-20 bg-white/10 rounded-full blur-xl animate-pulse" style={{ animationDelay: '3s' }} />
    </div>
  );
};

// Componente de sequência de boot
const BootSequence: React.FC<{ onComplete: () => void }> = ({ onComplete }) => {
  const [currentLine, setCurrentLine] = useState(0);
  const bootLines = [
    '[SYSTEM BOOTING...]',
    '[COGNITIVE MATRIX LOADED.]',
    '[NEURAL NETWORKS INITIALIZED.]',
    '[AWAITING CONNECTION...]',
    '[READY FOR INTERFACE.]'
  ];

  useEffect(() => {
    if (currentLine < bootLines.length) {
      const timer = setTimeout(() => {
        setCurrentLine(prev => prev + 1);
      }, 800);

      return () => clearTimeout(timer);
    } else {
      onComplete();
    }
  }, [currentLine, bootLines.length, onComplete]);

  return (
    <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-center">
      <div className="space-y-2">
        {bootLines.slice(0, currentLine + 1).map((line, index) => (
          <div
            key={index}
            className={`font-mono text-blue-400 text-lg md:text-xl lg:text-2xl drop-shadow-lg transition-all duration-500 ${
              index === currentLine ? 'animate-pulse' : ''
            }`}
            style={{
              opacity: index <= currentLine ? 1 : 0,
              transform: `translateY(${(index - currentLine) * 20}px)`,
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </div>
  );
};

const HomePage: React.FC = () => {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [isBootSequenceComplete, setIsBootSequenceComplete] = useState(false);

  // Efeito para redirecionar o usuário se ele já estiver logado
  useEffect(() => {
    if (user) {
      navigate('/chat');
    }
  }, [user, navigate]);

  // Função para lidar com o clique no botão de login
  const handleLogin = async () => {
    setIsLoading(true);
    try {
      await login();
      // CORREÇÃO: Adicionado redirecionamento explícito após o login
      // para garantir que o usuário seja enviado para a tela de chat.
      navigate('/chat');
    } catch (error) {
      console.error('❌ Erro no login:', error);
      // Adicione um feedback visual para o usuário aqui, se desejar
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen w-full overflow-hidden bg-slate-900">
      {/* Fundo Animado */}
      <img
        src="/videos/neural_network.gif"
        alt="Animação de rede neural ao fundo"
        className="absolute top-0 left-0 w-full h-full object-cover z-0"
        style={{
          filter: 'brightness(0.3) contrast(1.2) saturate(1.5)',
        }}
      />
      
      {/* Overlay escuro para garantir a legibilidade do texto sobre o fundo */}
      <div className="absolute top-0 left-0 w-full h-full bg-black/40 z-10" />
      
      {/* Partículas flutuantes */}
      <FloatingParticles />

      {/* Conteúdo Central */}
      <div className="relative z-20 flex flex-col items-center justify-center min-h-screen p-6 text-center text-white">
        
        {/* Logo da MTI */}
        <div className="absolute top-6 left-6 z-30">
          <div className="flex items-center space-x-4">
            <img
              src="/images/mti.png"
              alt="MTI Logo"
              className="w-16 h-16 object-contain"
            />
            <div className="text-white font-mono">
              <div className="text-sm font-bold">EMPRESA MATO-GROSSENSE</div>
              <div className="text-sm font-bold">DE TECNOLOGIA DA INFORMAÇÃO</div>
            </div>
          </div>
        </div>

        {/* Container Principal */}
        <div className="flex flex-col items-center max-w-4xl">
          
          {/* Título Principal com animação */}
          <div className="mb-8 animate-slide-in-top">
            <h1 className="text-6xl md:text-8xl font-bold mb-6 leading-tight">
              <span className="bg-gradient-to-r from-blue-400 to-blue-600 bg-clip-text text-transparent animate-glow">
                GovTech IA
              </span>
            </h1>
            <p className="text-xl md:text-2xl text-gray-300 max-w-3xl mx-auto leading-relaxed">
              O <span className="text-blue-400 font-semibold">Assistente de Gestão Inteligente</span> que revoluciona 
              a forma como a <span className="text-blue-400 font-semibold">MTI</span> acessa e utiliza suas informações
            </p>
          </div>

          {/* Sequência de boot ou conteúdo principal */}
          {!isBootSequenceComplete ? (
            <BootSequence onComplete={() => setIsBootSequenceComplete(true)} />
          ) : (
            <div className="animate-slide-in-bottom space-y-12">
              {/* Cards de recursos */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
                <div className="glass rounded-2xl p-6 hover-lift border border-blue-400/20">
                  <Brain className="w-12 h-12 text-blue-400 mx-auto mb-4" />
                  <h3 className="text-xl font-bold text-white mb-2">Sistema Avançado</h3>
                  <p className="text-gray-300">Baseado nos documentos internos da MTI</p>
                </div>
                <div className="glass rounded-2xl p-6 hover-lift border border-blue-400/20">
                  <Zap className="w-12 h-12 text-blue-400 mx-auto mb-4" />
                  <h3 className="text-xl font-bold text-white mb-2">Sistema Em Desenvolvimento</h3>
                  <p className="text-gray-300">Pode ocorrer alguns erros durante o uso</p>
                </div>
                <div className="glass rounded-2xl p-6 hover-lift border border-blue-400/20">
                  <Shield className="w-12 h-12 text-blue-400 mx-auto mb-4" />
                  <h3 className="text-xl font-bold text-white mb-2">Segurança Total</h3>
                  <p className="text-gray-300">Autenticação via MT Login</p>
                </div>
              </div>

              {/* Botão de Call-to-Action (CTA) */}
              <button
                onClick={handleLogin}
                disabled={isLoading}
                className="group relative inline-flex items-center px-12 py-6 bg-gradient-to-r from-blue-600 to-blue-700 text-white font-semibold text-xl rounded-full hover:from-blue-700 hover:to-blue-800 transition-all duration-500 transform hover:scale-105 shadow-2xl hover:shadow-blue-500/25 animate-glow backdrop-blur-sm border border-blue-400/30"
              >
                <Sparkles className="w-7 h-7 mr-4 group-hover:animate-spin" />
                {isLoading ? (
                  <span>Acessando...</span>
                ) : (
                  <>
                    <span>INICIAR CONEXÃO</span>
                    <ArrowRight className="w-6 h-6 ml-4 group-hover:translate-x-2 transition-transform duration-300" />
                  </>
                )}
                
                {/* Button Glow Effect */}
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-blue-700 rounded-full blur-xl opacity-50 group-hover:opacity-75 transition-opacity" />
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <footer className="absolute bottom-6 left-1/2 transform -translate-x-1/2 z-30">
        <div className="flex items-center space-x-8 text-gray-400 text-sm">
          <div className="flex items-center space-x-2">
            <Shield className="w-4 h-4" />
            <span>Segurança Total</span>
          </div>
          <div className="flex items-center space-x-2">
            <Brain className="w-4 h-4" />
            <span>Powered by AI</span>
          </div>
          <div className="flex items-center space-x-2">
            <Zap className="w-4 h-4" />
            <span>Assistente de Gestão</span>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default HomePage;
