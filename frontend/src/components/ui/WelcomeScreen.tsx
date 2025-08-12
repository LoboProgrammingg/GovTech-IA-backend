import React from 'react';
import { Bot, Globe, Shield, Zap } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';

const WelcomeScreen: React.FC = () => {
  const { isDarkMode } = useAuth();

  return (
    <div className="flex-1 flex items-center justify-center p-4">
      <div className="max-w-5xl w-full text-center px-4">
        <div className={`w-40 h-40 mx-auto mb-8 rounded-full flex items-center justify-center ${
          isDarkMode 
            ? 'bg-gradient-to-br from-blue-500/20 to-purple-500/20 border-2 border-blue-400/40' 
            : 'bg-gradient-to-br from-blue-500/10 to-purple-500/10 border-2 border-blue-400/40'
        }`}>
          <img
            src={isDarkMode ? "/images/mti.png" : "/images/mti02.png"}
            alt="MTI Logo"
            className="w-24 h-24 object-contain transition-all duration-500"
            onError={(e) => {
              const target = e.target as HTMLImageElement;
              target.style.display = 'none';
              const fallback = target.parentElement?.querySelector('.fallback-icon') as HTMLElement;
              if (fallback) fallback.style.display = 'flex';
            }}
          />
          <div className="fallback-icon hidden absolute inset-0 flex items-center justify-center">
            <Zap className={`w-24 h-24 ${isDarkMode ? 'text-blue-400' : 'text-blue-600'}`} />
          </div>
        </div>
        
        <h2 className={`text-4xl font-bold mb-4 ${
          isDarkMode ? 'text-white' : 'text-slate-800'
        }`}>
          GovTech IA
        </h2>
        <p className={`text-xl mb-8 ${
          isDarkMode ? 'text-slate-400' : 'text-slate-600'
        }`}>
          Seu assistente inteligente para informações do MTI
        </p>
        
        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className={`p-6 rounded-2xl border-2 transition-all duration-300 hover:scale-105 ${
            isDarkMode 
              ? 'bg-slate-800/60 border-slate-600/40 hover:border-blue-500/40' 
              : 'bg-white/60 border-slate-300/40 hover:border-blue-500/40'
          }`}>
            <Bot className={`w-12 h-12 mx-auto mb-4 ${
              isDarkMode ? 'text-blue-400' : 'text-blue-600'
            }`} />
            <h3 className={`text-lg font-semibold mb-2 ${
              isDarkMode ? 'text-white' : 'text-slate-800'
            }`}>
              IA Avançada
            </h3>
            <p className={`text-sm ${
              isDarkMode ? 'text-slate-400' : 'text-slate-600'
            }`}>
              Respostas inteligentes baseadas em dados oficiais
            </p>
          </div>
          
          <div className={`p-6 rounded-2xl border-2 transition-all duration-300 hover:scale-105 ${
            isDarkMode 
              ? 'bg-slate-800/60 border-slate-600/40 hover:border-green-500/40' 
              : 'bg-white/60 border-slate-300/40 hover:border-green-500/40'
          }`}>
            <Globe className={`w-12 h-12 mx-auto mb-4 ${
              isDarkMode ? 'text-green-400' : 'text-green-600'
            }`} />
            <h3 className={`text-lg font-semibold mb-2 ${
              isDarkMode ? 'text-white' : 'text-slate-800'
            }`}>
              Busca Web
            </h3>
            <p className={`text-sm ${
              isDarkMode ? 'text-slate-400' : 'text-slate-600'
            }`}>
              Informações atualizadas da internet
            </p>
          </div>
          
          <div className={`p-6 rounded-2xl border-2 transition-all duration-300 hover:scale-105 ${
            isDarkMode 
              ? 'bg-slate-800/60 border-slate-600/40 hover:border-purple-500/40' 
              : 'bg-white/60 border-slate-300/40 hover:border-purple-500/40'
          }`}>
            <Shield className={`w-12 h-12 mx-auto mb-4 ${
              isDarkMode ? 'text-purple-400' : 'text-purple-600'
            }`} />
            <h3 className={`text-lg font-semibold mb-2 ${
              isDarkMode ? 'text-white' : 'text-slate-800'
            }`}>
              Segurança Total
            </h3>
            <p className={`text-sm ${
              isDarkMode ? 'text-slate-400' : 'text-slate-600'
            }`}>
              Autenticação via MT Login
            </p>
          </div>
        </div>
        
        {/* Getting Started */}
        <div className={`p-6 rounded-2xl border-2 ${
          isDarkMode 
            ? 'bg-slate-800/40 border-slate-600/30' 
            : 'bg-white/40 border-slate-300/30'
        }`}>
          <h3 className={`text-lg font-semibold mb-2 ${
            isDarkMode ? 'text-white' : 'text-slate-800'
          }`}>
            Como começar?
          </h3>
          <p className={`text-sm ${
            isDarkMode ? 'text-slate-400' : 'text-slate-600'
          }`}>
            Digite sua pergunta na caixa de texto abaixo e pressione Enter para começar uma conversa com o assistente.
          </p>
        </div>
      </div>
    </div>
  );
};

export default WelcomeScreen;
