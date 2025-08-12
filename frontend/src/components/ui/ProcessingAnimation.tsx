import React, { useState, useEffect, useRef } from 'react';
import { Check, Loader2, Brain, Search, Sparkles, Zap, Globe, Cpu } from 'lucide-react';

interface ProcessingStep {
  id: string;
  text: string;
  icon?: React.ReactNode;
  completed?: boolean;
  progress?: number;
}

interface ProcessingAnimationProps {
  steps: ProcessingStep[];
  enabledTools: string[];
  isFinished: boolean;
  isDarkMode?: boolean;
}

const ProcessingAnimation: React.FC<ProcessingAnimationProps> = ({
  steps,
  enabledTools,
  isFinished,
  isDarkMode = true
}) => {
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [currentStepProgress, setCurrentStepProgress] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<number[]>([]);
  
  const progressIntervalRef = useRef<number | null>(null);

  // Filtrar steps baseado nas ferramentas habilitadas
  const filteredSteps = steps.filter(step => {
    if (step.id === 'web_search') return enabledTools.includes('web_search');
    if (step.id === 'reflection') return enabledTools.includes('reflection');
    return true;
  });

  // Calcular progresso total
  const totalProgress = filteredSteps.length > 0 
    ? ((completedSteps.length + (currentStepProgress / 100)) / filteredSteps.length) * 100
    : 0;

  // Função para obter ícone do step
  const getStepIcon = (stepId: string) => {
    switch (stepId) {
      case 'web_search':
        return <Globe className="w-4 h-4" />;
      case 'reflection':
        return <Brain className="w-4 h-4" />;
      case 'thinking':
        return <Cpu className="w-4 h-4" />;
      case 'generating':
        return <Zap className="w-4 h-4" />;
      default:
        return <Loader2 className="w-4 h-4" />;
    }
  };

  // Função para iniciar um step
  const startStep = (stepIndex: number) => {
    if (stepIndex >= filteredSteps.length) return;

    setCurrentStepIndex(stepIndex);
    setCurrentStepProgress(0);

    // Progresso linear de 4 segundos (mais rápido)
    const stepDuration = 4000;
    const updateInterval = 100;
    const progressIncrement = (updateInterval / stepDuration) * 100;

    progressIntervalRef.current = setInterval(() => {
      setCurrentStepProgress((prev) => {
        const newProgress = prev + progressIncrement;
        if (newProgress >= 100) {
          if (progressIntervalRef.current) {
            clearInterval(progressIntervalRef.current);
            progressIntervalRef.current = null;
          }
          
          setCompletedSteps(prev => [...prev, stepIndex]);
          
          // Aguardar 100ms antes de iniciar o próximo step
          setTimeout(() => {
            startStep(stepIndex + 1);
          }, 100);
          
          return 100;
        }
        return newProgress;
      });
    }, updateInterval);
  };

  // Iniciar processamento
  useEffect(() => {
    if (filteredSteps.length > 0 && !isFinished) {
      setCurrentStepIndex(0);
      setCurrentStepProgress(0);
      setCompletedSteps([]);
      
      setTimeout(() => {
        startStep(0);
      }, 200);
    }

    return () => {
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
        progressIntervalRef.current = null;
      }
    };
  }, [filteredSteps.length, isFinished]);

  // Cleanup
  useEffect(() => {
    return () => {
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
        progressIntervalRef.current = null;
      }
    };
  }, []);

  return (
    <div className={`inline-block w-full max-w-lg rounded-xl p-4 ${
      isDarkMode
        ? 'bg-slate-700/40'
        : 'bg-white/40'
    }`}>
      
      {/* Header - Compact */}
      <div className="flex items-center justify-center space-x-2 mb-3">
        <div className="relative">
          {isFinished ? (
            <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
              isDarkMode ? 'bg-green-500/20' : 'bg-green-500/10'
            }`}>
              <Check className="w-4 h-4 text-green-400" />
            </div>
          ) : (
            <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
              isDarkMode ? 'bg-blue-500/20' : 'bg-blue-500/10'
            }`}>
              <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />
            </div>
          )}
        </div>
        
        <div className="text-center">
          <h4 className={`text-sm font-semibold ${
            isDarkMode ? 'text-white' : 'text-slate-800'
          }`}>
            {isFinished ? 'Resposta Pronta!' : 'Processando...'}
          </h4>
        </div>
      </div>

      {/* Progress Bar - Compact */}
      <div className="mb-3">
        <div className={`w-full h-1 rounded-full overflow-hidden ${
          isDarkMode ? 'bg-slate-700' : 'bg-slate-200'
        }`}>
          <div
            className={`h-full rounded-full transition-all duration-300 ease-out ${
              isDarkMode ? 'bg-gradient-to-r from-blue-500 to-blue-600' : 'bg-gradient-to-r from-blue-500 to-blue-600'
            }`}
            style={{ width: `${totalProgress}%` }}
          ></div>
        </div>
      </div>

      {/* Current Step - Compact */}
      {filteredSteps[currentStepIndex] && (
        <div className={`flex items-center space-x-2 p-2 rounded-lg border ${
          isDarkMode
            ? 'bg-slate-700/50 border-slate-600/50'
            : 'bg-slate-100/50 border-slate-300/50'
        }`}>
          <div className={`w-5 h-5 rounded-md flex items-center justify-center ${
            isDarkMode ? 'bg-blue-500/20' : 'bg-blue-500/10'
          }`}>
            {getStepIcon(filteredSteps[currentStepIndex].id)}
          </div>
          <span className={`text-xs font-medium ${
            isDarkMode ? 'text-slate-300' : 'text-slate-600'
          }`}>
            {filteredSteps[currentStepIndex].text}
          </span>
          <div className="w-2.5 h-2.5 border border-blue-400 border-t-transparent rounded-full animate-spin ml-auto"></div>
        </div>
      )}

      {/* Status Footer - Compact */}
      <div className="flex items-center justify-center space-x-2 mt-3 pt-2 border-t border-slate-500/20">
        <Sparkles className={`w-3 h-3 ${
          isFinished ? 'animate-pulse text-blue-400' : 'text-green-400'
        }`} />
        <span className={`text-xs ${
          isDarkMode ? 'text-slate-400' : 'text-slate-500'
        }`}>
          {isFinished 
            ? 'Resposta gerada com sucesso' 
            : 'Aguarde enquanto processamos...'
          }
        </span>
      </div>
    </div>
  );
};

export default ProcessingAnimation;
