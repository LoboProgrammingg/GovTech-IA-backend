import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
  Send,
  Globe,
  Brain as BrainIcon,
  AlertCircle,
  Plus,
  LogOut,
  Check,
} from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { getToken, isAuthenticated, clearAllTokens } from '@/lib/keycloak';
import TechLoadingSpinner from '@/components/ui/TechLoadingSpinner';
import TechBackground from '@/components/ui/TechBackground';
import TechParticles from '@/components/ui/TechParticles';
import ChatHeader from '@/components/ui/ChatHeader';

// Types
interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  webSearchUsed?: boolean;
  reflectionUsed?: boolean;
}

interface ProcessingStep {
  id: string;
  text: string;
  icon: React.ReactNode;
  completed: boolean;
  progress?: number;
}

interface ToolConfig {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  enabled: boolean;
  color: string;
  gradient: string;
}

// Constants
const PROCESSING_STEPS: ProcessingStep[] = [
  {
    id: 'thinking',
    text: 'Analisando pergunta...',
    icon: <BrainIcon className="h-4 w-4" />,
    completed: false,
  },
  {
    id: 'web-search',
    text: 'Buscando informações na web...',
    icon: <Globe className="h-4 w-4" />,
    completed: false,
  },
  {
    id: 'reflection',
    text: 'Processando reflexão...',
    icon: <BrainIcon className="h-4 w-4" />,
    completed: false,
  },
  {
    id: 'generating',
    text: 'Gerando resposta...',
    icon: <Send className="h-4 w-4" />,
    completed: false,
  },
];

const TOOLS_CONFIG: ToolConfig[] = [
  {
    id: 'web-search',
    name: 'Busca na Web',
    description: 'Busca informações atualizadas na web para enriquecer as respostas',
    icon: <Globe className="h-4 w-4" />,
    enabled: false,
    color: 'text-blue-400',
    gradient: 'from-blue-500 to-cyan-600'
  },
  {
    id: 'reflection',
    name: 'Reflexão IA',
    description: 'Permite que a IA pense melhor antes de responder, analisando a pergunta e o contexto de forma estruturada',
    icon: <BrainIcon className="h-4 w-4" />,
    enabled: false,
    color: 'text-purple-400',
    gradient: 'from-purple-500 to-pink-600'
  }
];

// Custom Hooks
const useChatTools = () => {
  const [tools, setTools] = useState<ToolConfig[]>(TOOLS_CONFIG);

  const toggleTool = useCallback((toolId: string) => {
    setTools(prev => prev.map(tool => 
      tool.id === toolId ? { ...tool, enabled: !tool.enabled } : tool
    ));
  }, []);

  const getEnabledTools = useCallback(() => {
    return tools.filter(tool => tool.enabled);
  }, [tools]);

  return { tools, toggleTool, getEnabledTools };
};

// Components
const TechSidebar: React.FC<{
  tools: ToolConfig[];
  onToggleTool: (toolId: string) => void;
  onLogout: () => void;
  user: any;
}> = ({ tools, onToggleTool, onLogout, user }) => {
  return (
    <div className="w-80 bg-gray-900/95 backdrop-blur-xl border-r border-gray-800 p-6 flex flex-col">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-4">
          <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-cyan-600 rounded-xl flex items-center justify-center">
            <BrainIcon className="h-6 w-6 text-white" />
          </div>
          <div>
            <h2 className="text-white font-bold text-lg">GovTech IA</h2>
            <p className="text-gray-400 text-sm">Assistente Inteligente</p>
          </div>
        </div>
        
        {user && (
          <div className="bg-gray-800/50 rounded-lg p-3">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-cyan-600 rounded-full flex items-center justify-center">
                <span className="text-xs font-medium text-white">U</span>
              </div>
              <div>
                <p className="text-white text-sm font-medium">{user.name || 'Usuário'}</p>
                <p className="text-gray-400 text-xs">{user.email || 'user@example.com'}</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Tools Section */}
      <div className="flex-1">
        <h3 className="text-white font-semibold mb-4">Ferramentas IA</h3>
        <div className="space-y-3">
          {tools.map((tool) => (
            <div
              key={tool.id}
              className={`p-3 rounded-lg border transition-all duration-200 cursor-pointer ${
                tool.enabled
                  ? 'bg-gradient-to-r ' + tool.gradient + ' border-transparent'
                  : 'bg-gray-800/50 border-gray-700 hover:border-gray-600'
              }`}
              onClick={() => onToggleTool(tool.id)}
            >
              <div className="flex items-center space-x-3">
                <div className={`${tool.enabled ? 'text-white' : tool.color}`}>
                  {tool.icon}
                </div>
                <div className="flex-1">
                  <p className={`text-sm font-medium ${tool.enabled ? 'text-white' : 'text-gray-200'}`}>
                    {tool.name}
                  </p>
                  <p className={`text-xs ${tool.enabled ? 'text-white/80' : 'text-gray-400'}`}>
                    {tool.description}
                  </p>
                </div>
                <div className={`w-3 h-3 rounded-full ${tool.enabled ? 'bg-white' : 'bg-gray-600'}`} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Logout Button */}
      <div className="mt-6">
        <button
          onClick={onLogout}
          className="w-full bg-red-600/20 hover:bg-red-600/30 text-red-400 hover:text-red-300 px-4 py-3 rounded-lg border border-red-500/30 hover:border-red-500/50 transition-all duration-200 flex items-center justify-center space-x-2"
        >
          <LogOut className="h-4 w-4" />
          <span>Sair</span>
        </button>
      </div>
    </div>
  );
};

const MessageBubble: React.FC<{
  message: Message;
  onReaction?: (messageId: string, reactionType: string) => void;
}> = ({ message, onReaction }) => {
  const [showReactions, setShowReactions] = useState(false);

  const formatTimestamp = (timestamp: Date) => {
    return timestamp.toLocaleTimeString('pt-BR', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  const formatMarkdown = (text: string) => {
    try {
      return text
        // Headers
        .replace(/^### (.*$)/gim, '<h3 class="text-lg font-medium mb-2 mt-4 first:mt-0 text-gray-300">$1</h3>')
        .replace(/^## (.*$)/gim, '<h2 class="text-xl font-semibold mb-3 mt-5 first:mt-0 text-gray-200 border-l-4 border-blue-400 pl-3">$1</h2>')
        .replace(/^# (.*$)/gim, '<h1 class="text-2xl font-bold mb-4 mt-6 first:mt-0 text-white border-b-2 border-blue-500 pb-2">$1</h1>')
        // Bold
        .replace(/\*\*(.*?)\*\*/g, '<strong class="font-bold text-white">$1</strong>')
        // Italic
        .replace(/\*(.*?)\*/g, '<em class="italic text-gray-300">$1</em>')
        // Code blocks
        .replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre class="bg-gray-800 rounded-lg p-4 overflow-x-auto my-4 text-sm border border-gray-700"><code class="text-blue-400">$2</code></pre>')
        // Inline code
        .replace(/`(.*?)`/g, '<code class="bg-gray-800 text-blue-400 px-1 py-0.5 rounded text-sm font-mono">$1</code>')
        // Links
        .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="text-blue-400 hover:text-blue-300 underline">$1</a>')
        // Lists
        .replace(/^\* (.*$)/gim, '<li class="text-gray-300 leading-relaxed">$1</li>')
        .replace(/^- (.*$)/gim, '<li class="text-gray-300 leading-relaxed">$1</li>')
        // Process sections
        .replace(/🌐 \*\*PROCESSO DE BUSCA NA WEB\*\*/g, '<div class="bg-blue-900/20 border border-blue-500/30 rounded-lg p-4 my-4"><h3 class="text-lg font-semibold text-blue-400 mb-3">🌐 PROCESSO DE BUSCA NA WEB</h3>')
        .replace(/🧠 \*\*PROCESSO DE PENSAMENTO DA IA\*\*/g, '<div class="bg-purple-900/20 border border-purple-500/30 rounded-lg p-4 my-4"><h3 class="text-lg font-semibold text-purple-400 mb-3">🧠 PROCESSO DE PENSAMENTO DA IA</h3>')
        .replace(/📝 \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-blue-300 mt-4 mb-2">📝 PASSO $1</h4>')
        .replace(/🔍 \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-blue-300 mt-4 mb-2">🔍 PASSO $1</h4>')
        .replace(/✅ \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-green-300 mt-4 mb-2">✅ PASSO $1</h4>')
        .replace(/📊 \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-blue-300 mt-4 mb-2">📊 PASSO $1</h4>')
        .replace(/📝 \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-purple-300 mt-4 mb-2">📝 PASSO $1</h4>')
        .replace(/🎯 \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-purple-300 mt-4 mb-2">🎯 PASSO $1</h4>')
        .replace(/🤔 \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-purple-300 mt-4 mb-2">🤔 PASSO $1</h4>')
        .replace(/✨ \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-purple-300 mt-4 mb-2">✨ PASSO $1</h4>')
        .replace(/⚠️ \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-yellow-300 mt-4 mb-2">⚠️ PASSO $1</h4>')
        .replace(/❌ \*\*PASSO \d+: (.*?)\*\*/g, '<h4 class="text-md font-semibold text-red-300 mt-4 mb-2">❌ PASSO $1</h4>')
        .replace(/✅ \*\*RESULTADO FINAL\*\*/g, '<h4 class="text-md font-semibold text-green-400 mt-4 mb-2">✅ RESULTADO FINAL</h4>')
        .replace(/🎯 \*\*RESULTADO FINAL\*\*/g, '<h4 class="text-md font-semibold text-green-400 mt-4 mb-2">🎯 RESULTADO FINAL</h4>')
        // Close process sections
        .replace(/---/g, '</div>')
        // Paragraphs
        .replace(/\n\n/g, '</p><p class="mb-4 last:mb-0 leading-relaxed text-gray-300">')
        .replace(/^(?!<[h|p|li|pre|code|div|a])(.*$)/gim, '<p class="mb-4 last:mb-0 leading-relaxed text-gray-300">$1</p>');
    } catch (error) {
      console.error('❌ Erro ao formatar markdown:', error);
      return text;
    }
  };

  return (
    <div className={`flex ${message.isUser ? 'justify-end' : 'justify-start'} group`}>
      <div className={`max-w-4xl ${
        message.isUser
          ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-2xl rounded-br-md'
          : 'bg-gray-800/80 backdrop-blur-sm text-gray-100 rounded-2xl rounded-bl-md border border-gray-700'
      } p-4 shadow-xl hover:shadow-2xl transition-all duration-300`}>
        
        {/* Message Header */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-2">
            {message.isUser ? (
              <div className="w-6 h-6 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-full flex items-center justify-center">
                <span className="text-xs font-medium">U</span>
              </div>
            ) : (
              <div className="w-6 h-6 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
                <BrainIcon className="h-3 w-3 text-white" />
              </div>
            )}
            <span className="text-xs opacity-70">
              {message.isUser ? 'Você' : 'GovTech IA'}
            </span>
            
            {/* Tool badges */}
            <div className="flex items-center space-x-1">
              {message.webSearchUsed && (
                <div className="flex items-center space-x-1 text-xs opacity-70 bg-blue-500/20 text-blue-400 px-2 py-1 rounded-full">
                  <Globe className="h-3 w-3" />
                  <span>Web</span>
                </div>
              )}
              {message.reflectionUsed && (
                <div className="flex items-center space-x-1 text-xs opacity-70 bg-purple-500/20 text-purple-400 px-2 py-1 rounded-full">
                  <BrainIcon className="h-3 w-3" />
                  <span>Reflexão</span>
                </div>
              )}
            </div>
          </div>
          
          <div className="flex items-center space-x-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
            <span className="text-xs text-gray-400">
              {formatTimestamp(message.timestamp)}
            </span>
            <button
              onClick={() => setShowReactions(!showReactions)}
              className="text-gray-400 hover:text-white transition-colors duration-200"
            >
              <Plus className="h-3 w-3" />
            </button>
          </div>
        </div>

        {/* Message Content */}
        <div
          className={`prose prose-invert max-w-none ${
            message.isUser ? 'text-white' : 'text-gray-100'
          }`}
          dangerouslySetInnerHTML={{
            __html: message.isUser ? message.text : formatMarkdown(message.text),
          }}
        />

        {/* Reactions */}
        {showReactions && (
          <div className="mt-3 flex items-center space-x-2">
            {['👍', '👎', '❤️', '😂', '😮', '😢', '😠'].map((emoji) => (
              <button
                key={emoji}
                onClick={() => onReaction?.(message.id, emoji)}
                className="text-lg hover:scale-125 transition-transform duration-200"
              >
                {emoji}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

const ProcessingAnimation: React.FC<{
  steps: ProcessingStep[];
}> = ({ steps }) => (
  <div className="flex justify-start">
    <div className="bg-gray-800/80 backdrop-blur-sm text-gray-100 rounded-2xl rounded-bl-md border border-gray-700 p-4 shadow-xl max-w-2xl">
      <div className="space-y-3">
        {steps.map((step, index) => (
          <div key={step.id} className="flex items-center space-x-3">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
              step.completed 
                ? 'bg-green-500 text-white' 
                : 'bg-gray-600 text-gray-400'
            }`}>
              {step.completed ? (
                <Check className="h-4 w-4" />
              ) : (
                step.icon
              )}
            </div>
            <div className="flex-1">
              <p className={`text-sm ${step.completed ? 'text-gray-300' : 'text-gray-400'}`}>
                {step.text}
              </p>
              {step.progress !== undefined && step.progress > 0 && step.progress < 100 && (
                <div className="mt-1 w-full bg-gray-700 rounded-full h-1">
                  <div 
                    className="bg-blue-500 h-1 rounded-full transition-all duration-300"
                    style={{ width: `${step.progress}%` }}
                  />
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  </div>
);

const ChatInput: React.FC<{
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  isProcessing: boolean;
  enabledTools: ToolConfig[];
}> = ({ value, onChange, onSubmit, isProcessing, enabledTools }) => {
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSubmit();
    }
  };

  return (
    <div className="bg-gray-900/95 backdrop-blur-xl border-t border-gray-800 p-4">
      <div className="flex items-end space-x-4">
        <div className="flex-1">
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Digite sua mensagem..."
            className="w-full bg-gray-800/50 border border-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-400 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={1}
            disabled={isProcessing}
          />
        </div>
        
        <button
          onClick={onSubmit}
          disabled={isProcessing || !value.trim()}
          className="bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 disabled:from-gray-600 disabled:to-gray-700 text-white px-6 py-3 rounded-lg transition-all duration-200 flex items-center space-x-2 disabled:cursor-not-allowed"
        >
          {isProcessing ? (
            <TechLoadingSpinner size="sm" />
          ) : (
            <Send className="h-4 w-4" />
          )}
          <span className="hidden sm:inline">Enviar</span>
        </button>
      </div>
      
      {/* Enabled Tools Indicator */}
      {enabledTools.length > 0 && (
        <div className="mt-3 flex items-center space-x-2">
          <span className="text-xs text-gray-400">Ferramentas ativas:</span>
          {enabledTools.map((tool) => (
            <div
              key={tool.id}
              className={`flex items-center space-x-1 text-xs px-2 py-1 rounded-full ${
                tool.id === 'web-search' 
                  ? 'bg-blue-500/20 text-blue-400' 
                  : 'bg-purple-500/20 text-purple-400'
              }`}
            >
              {tool.icon}
              <span>{tool.name}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Main Component
const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingSteps, setProcessingSteps] = useState<ProcessingStep[]>([]);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { tools, toggleTool, getEnabledTools } = useChatTools();

  // Debug: Verificar estado da autenticação
  useEffect(() => {
    console.log('🔍 DEBUG - Estado da autenticação:');
    console.log('👤 User do AuthContext:', user);
    console.log('🔐 isAuthenticated():', isAuthenticated());
    console.log('🔑 getToken():', getToken() ? 'Presente' : 'Ausente');
  }, [user]);

  // Verificação periódica de autenticação (muito menos frequente)
  useEffect(() => {
    const authCheckInterval = setInterval(() => {
      if (!isAuthenticated()) {
        console.log('⚠️ Usuário desconectado detectado! Redirecionando...');
        clearAllTokens();
        navigate('/login');
      }
    }, 300000); // Verificar a cada 5 minutos (muito menos intrusivo)

    return () => clearInterval(authCheckInterval);
  }, [navigate]);

  const scrollToBottom = useCallback(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ 
        behavior: 'smooth',
        block: 'end',
        inline: 'nearest'
      });
    }
  }, []);

  // Auto-scroll quando novas mensagens são adicionadas
  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  const startProcessingAnimation = useCallback(() => {
    const enabledTools = getEnabledTools();
    let steps = PROCESSING_STEPS;
    
    if (!enabledTools.find(t => t.id === 'web-search')) {
      steps = steps.filter(step => step.id !== 'web-search');
    }
    if (!enabledTools.find(t => t.id === 'reflection')) {
      steps = steps.filter(step => step.id !== 'reflection');
    }
    
    setProcessingSteps(steps.map(step => ({ ...step, completed: false, progress: 0 })));
  }, [getEnabledTools]);

  const simulateProcessingSteps = useCallback(() => {
    let currentStep = 0;
    const interval = setInterval(() => {
      if (currentStep < processingSteps.length) {
        setProcessingSteps(prev => 
          prev.map((step, index) => {
            if (index === currentStep) {
              return { ...step, completed: true, progress: 100 };
            } else if (index === currentStep + 1) {
              return { ...step, progress: 50 };
            }
            return step;
          })
        );
        currentStep++;
      } else {
        clearInterval(interval);
      }
    }, 1000);
  }, [processingSteps.length]);

  const handleLogout = useCallback(async () => {
    try {
      await logout();
      navigate('/login');
    } catch (error) {
      console.error('Erro no logout:', error);
    }
  }, [logout, navigate]);

  const handleSubmit = useCallback(async () => {
    if (!inputValue.trim() || isProcessing) return;

    setError(null);
    const enabledTools = getEnabledTools();

    const token = getToken();
    if (!token) {
      console.log('❌ Token não encontrado! Redirecionando para login...');
      navigate('/login');
      return;
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      text: inputValue,
      isUser: true,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsProcessing(true);
    startProcessingAnimation();
    simulateProcessingSteps();

    try {
      console.log('🚀 Enviando pergunta para a API...');
      console.log('📝 Pergunta:', inputValue);
      console.log('🛠️ Ferramentas ativas:', enabledTools.map(t => t.name));
      console.log('🔑 Token presente:', !!token);

      const response = await fetch('/api/chat/multi', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          pergunta: inputValue,
          session_id: 'default-session',
          use_web_search: enabledTools.find(t => t.id === 'web-search')?.enabled || false,
          use_reflection: enabledTools.find(t => t.id === 'reflection')?.enabled || false,
        }),
      });

      console.log('📡 Resposta da API:', response.status, response.statusText);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('❌ Erro na API:', errorText);
        
        if (response.status === 401) {
          console.log('❌ Sessão expirada! Redirecionando para login...');
          // Limpar tokens inválidos
          clearAllTokens();
          navigate('/login');
          return;
        }
        
        throw new Error(`Erro na API: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      console.log('✅ Dados recebidos:', data);

      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: data.resposta,
        isUser: false,
        timestamp: new Date(),
        webSearchUsed: data.web_search_used,
        reflectionUsed: data.reflection_used,
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('❌ Erro ao enviar mensagem:', error);
      
      // Verificar se o erro é de autenticação
      if (error instanceof Error && error.message.includes('401')) {
        console.log('❌ Erro de autenticação! Redirecionando para login...');
        clearAllTokens();
        navigate('/login');
        return;
      }
      
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: `Desculpe, ocorreu um erro ao processar sua mensagem: ${error instanceof Error ? error.message : 'Erro desconhecido'}. Tente novamente.`,
        isUser: false,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
      setError(error instanceof Error ? error.message : 'Erro desconhecido');
    } finally {
      setIsProcessing(false);
      setProcessingSteps([]);
    }
  }, [inputValue, isProcessing, getEnabledTools, startProcessingAnimation, simulateProcessingSteps, navigate]);

  // Adicionar mensagem de boas-vindas
  useEffect(() => {
    if (messages.length === 0) {
      const welcomeMessage: Message = {
        id: 'welcome',
        text: 'Olá! Sou o assistente IA da GovTech. Como posso ajudá-lo hoje?',
        isUser: false,
        timestamp: new Date(),
      };
      setMessages([welcomeMessage]);
    }
  }, [messages.length]);

  return (
    <div className="flex h-screen bg-gray-900 relative overflow-hidden">
      {/* Background Elements */}
      <TechBackground />
      <TechParticles count={20} />
      
      {/* Sidebar */}
      <TechSidebar
        tools={tools}
        onToggleTool={toggleTool}
        onLogout={handleLogout}
        user={user}
      />

      {/* Chat Area */}
      <div className="flex-1 flex flex-col relative z-10">
        {/* Header */}
        <ChatHeader
          title="GovTech IA"
          subtitle="Assistente Inteligente"
          status="online"
          onSettingsClick={() => console.log('Settings clicked')}
          onSearchClick={() => console.log('Search clicked')}
          onFilterClick={() => console.log('Filter clicked')}
          onMoreClick={() => console.log('More clicked')}
        />

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {messages.map((message) => (
            <MessageBubble
              key={message.id}
              message={message}
              onReaction={(messageId, reactionType) => {
                console.log('Reação:', messageId, reactionType);
              }}
            />
          ))}

          {/* Processing Animation */}
          {isProcessing && processingSteps.length > 0 && (
            <ProcessingAnimation steps={processingSteps} />
          )}

          {/* Error Display */}
          {error && (
            <div className="flex justify-start">
              <div className="bg-red-600/20 backdrop-blur-sm text-red-400 rounded-2xl rounded-bl-md border border-red-500/30 p-4 shadow-xl">
                <div className="flex items-center space-x-2">
                  <AlertCircle className="h-4 w-4" />
                  <span className="text-sm font-medium">Erro</span>
                  <span className="text-xs">{error}</span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <ChatInput
          value={inputValue}
          onChange={setInputValue}
          onSubmit={handleSubmit}
          isProcessing={isProcessing}
          enabledTools={getEnabledTools()}
        />
      </div>
    </div>
  );
};

export default ChatInterface; 