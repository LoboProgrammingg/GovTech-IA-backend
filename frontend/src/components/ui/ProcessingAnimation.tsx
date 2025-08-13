import React, { useState, useEffect } from 'react';
import { Check, Loader2, Brain, Globe, Sparkles } from 'lucide-react';

interface ProcessingAnimationProps {
  enabledTools: string[];
  isFinished: boolean;
  isDarkMode?: boolean;
}

const ProcessingAnimation: React.FC<ProcessingAnimationProps> = ({
  enabledTools,
  isFinished,
  isDarkMode = true
}) => {
  const [dots, setDots] = useState('');

  // Animação simples de pontos
  useEffect(() => {
    if (!isFinished) {
      const interval = setInterval(() => {
        setDots(prev => prev.length >= 3 ? '' : prev + '.');
      }, 500);
      
      return () => clearInterval(interval);
    }
  }, [isFinished]);

  // Determinar texto baseado nas ferramentas habilitadas
  const getProcessingText = () => {
    const tools = [];
    if (enabledTools.includes('web_search')) tools.push('busca na web');
    if (enabledTools.includes('reflection')) tools.push('reflexão');
    
    if (tools.length === 0) return 'Processando sua pergunta';
    if (tools.length === 1) return `Processando com ${tools[0]}`;
    return `Processando com ${tools.join(' e ')}`;
  };

  return (
    <div className={`inline-block w-full max-w-md rounded-xl p-4 ${
      isDarkMode ? 'bg-slate-700/40' : 'bg-white/40'
    }`}>
      
      {/* Header Simples */}
      <div className="flex items-center justify-center space-x-3 mb-4">
        <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
          isFinished 
            ? (isDarkMode ? 'bg-green-500/20' : 'bg-green-500/10')
            : (isDarkMode ? 'bg-blue-500/20' : 'bg-blue-500/10')
        }`}>
          {isFinished ? (
            <Check className="w-5 h-5 text-green-400" />
          ) : (
            <Loader2 className="w-5 h-5 text-blue-400 animate-spin" />
          )}
        </div>
        
        <div className="text-center">
          <h4 className={`text-sm font-semibold ${
            isDarkMode ? 'text-white' : 'text-slate-800'
          }`}>
            {isFinished ? 'Resposta Pronta!' : 'IA Processando'}
          </h4>
          <p className={`text-xs ${
            isDarkMode ? 'text-slate-400' : 'text-slate-600'
          }`}>
            {isFinished ? 'Sua resposta foi gerada' : getProcessingText() + dots}
          </p>
        </div>
      </div>

      {/* Indicadores de Ferramentas */}
      {!isFinished && (
        <div className="flex items-center justify-center space-x-4 mb-3">
          {enabledTools.includes('web_search') && (
            <div className={`flex items-center space-x-1 px-2 py-1 rounded-md ${
              isDarkMode ? 'bg-blue-500/10' : 'bg-blue-500/5'
            }`}>
              <Globe className="w-3 h-3 text-blue-400" />
              <span className={`text-xs ${
                isDarkMode ? 'text-blue-300' : 'text-blue-600'
              }`}>Web</span>
            </div>
          )}
          
          {enabledTools.includes('reflection') && (
            <div className={`flex items-center space-x-1 px-2 py-1 rounded-md ${
              isDarkMode ? 'bg-purple-500/10' : 'bg-purple-500/5'
            }`}>
              <Brain className="w-3 h-3 text-purple-400" />
              <span className={`text-xs ${
                isDarkMode ? 'text-purple-300' : 'text-purple-600'
              }`}>Reflexão</span>
            </div>
          )}
        </div>
      )}

      {/* Barra de Progresso Simples */}
      <div className="mb-3">
        <div className={`w-full h-1.5 rounded-full overflow-hidden ${
          isDarkMode ? 'bg-slate-700' : 'bg-slate-200'
        }`}>
          <div
            className={`h-full rounded-full transition-all duration-1000 ease-out ${
              isFinished 
                ? 'bg-green-500' 
                : 'bg-gradient-to-r from-blue-500 to-blue-600 animate-pulse'
            }`}
            style={{ 
              width: isFinished ? '100%' : '85%',
              animation: isFinished ? 'none' : 'pulse 2s infinite'
            }}
          ></div>
        </div>
      </div>

      {/* Footer Simples */}
      <div className="flex items-center justify-center space-x-2">
        <Sparkles className={`w-3 h-3 ${
          isFinished ? 'text-green-400' : 'text-blue-400 animate-pulse'
        }`} />
        <span className={`text-xs ${
          isDarkMode ? 'text-slate-400' : 'text-slate-500'
        }`}>
          {isFinished 
            ? 'Resposta gerada com sucesso' 
            : 'Aguarde um momento...'
          }
        </span>
      </div>
    </div>
  );
};

export default ProcessingAnimation;
