import React, { useState, useEffect, useRef, useCallback } from 'react';
import { 
  Bot, 
  Globe, 
  Shield, 
  Zap, 
  Clock, 
  Activity, 
  Building2, 
  MessageCircle,
  Trash2,
  AlertCircle,
  Sparkles
} from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { useChatAPI } from '../../hooks/useChatAPI';
import { useChatSession } from '../../hooks/useChatSession';
import { useChatTools } from '../../hooks/useChatTools';
import { useToast } from '../../hooks/useToast';
import Toast from '../ui/Toast';
import ChatHeader from '../ui/ChatHeader';
import WelcomeScreen from '../ui/WelcomeScreen';
import ToolToggle from '../ui/ToolToggle';
import ChatInput from '../ui/ChatInput';
import MessageBubble from '../ui/MessageBubble';
import ProcessingAnimation from '../ui/ProcessingAnimation';
import { useNavigate } from 'react-router-dom';

const ChatInterface: React.FC = () => {
  const { user, isDarkMode, toggleTheme } = useAuth();
  const { addToast } = useToast();
  const navigate = useNavigate();
  
  const {
    messages,
    addMessage,
    clearMessages
  } = useChatSession();

  const {
    isProcessing,
    sendMessage
  } = useChatAPI();

  const {
    tools,
    toggleTool,
    getEnabledTools
  } = useChatTools();

  const enabledTools = getEnabledTools();

  // Processing steps configuration
  const processingSteps = [
    { id: 'thinking', text: 'Analisando sua pergunta...' },
    { id: 'web_search', text: 'Buscando informações na web...' },
    { id: 'reflection', text: 'Processando com reflexão IA...' },
    { id: 'generating', text: 'Gerando resposta...' }
  ];

  const [showWelcome, setShowWelcome] = useState(true);
  const [isHeaderCollapsed, setIsHeaderCollapsed] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const [chatState, setChatState] = useState({
    isTyping: false,
    isFinished: false,
    error: null as string | null
  });
  
  const headerRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const isProcessingOrTyping = isProcessing || chatState.isTyping;

  useEffect(() => {
    if (messages.length > 0) {
      setShowWelcome(false);
    }
  }, [messages.length]);

  // Header collapse logic
  useEffect(() => {
    const handleScroll = () => {
      if (headerRef.current) {
        const scrollTop = window.scrollY;
        setIsHeaderCollapsed(scrollTop > 30);
      }
    };

    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Handle clear chat with toast
  const handleClearChat = useCallback(() => {
    clearMessages();
    addToast('success', 'Histórico de conversa limpo com sucesso!');
  }, [clearMessages, addToast]);

  // Handle tool toggle with toast
  const handleToggleTool = useCallback((toolId: string) => {
    toggleTool(toolId);
    const toolName = toolId === 'web_search' ? 'Busca Web' : 'Reflexão IA';
    const isEnabled = enabledTools.find(t => t.id === toolId)?.enabled;
    addToast(
      'info', 
      `${toolName} ${isEnabled ? 'desativada' : 'ativada'}!`
    );
  }, [toggleTool, enabledTools, addToast]);

  // Debug theme toggle
  const handleThemeToggle = useCallback(() => {
    console.log('🎨 Toggle theme clicked, current isDarkMode:', isDarkMode);
    toggleTheme();
  }, [isDarkMode, toggleTheme]);

  // Handle send message
  const handleSendMessage = useCallback(async () => {
    if (!inputValue.trim() || isProcessingOrTyping) return;

    const userMessage = {
      id: Date.now().toString(),
      text: inputValue.trim(),
      isUser: true,
      timestamp: new Date()
    };
    
    addMessage(userMessage);
    setInputValue('');
    
    setChatState(prev => ({
      ...prev,
      isTyping: true,
      isFinished: false,
      error: null
    }));

    try {
      const assistantMessage = await sendMessage(inputValue.trim(), enabledTools);
      addMessage(assistantMessage);
      
      setChatState(prev => ({
        ...prev,
        isFinished: true
      }));
      
      addToast('success', 'Mensagem enviada!');
      
      setTimeout(() => {
        setChatState(prev => ({
          ...prev,
          isTyping: false,
          isFinished: false
        }));
      }, 2000);
      
    } catch (error) {
      console.error('Erro ao enviar mensagem:', error);
      
      const errorMessage = {
        id: (Date.now() + 1).toString(),
        text: 'Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente.',
        isUser: false,
        timestamp: new Date(),
      };
      
      addMessage(errorMessage);
      setChatState(prev => ({
        ...prev,
        isTyping: false,
        isFinished: false,
        error: 'Erro ao processar mensagem'
      }));
      
      addToast('error', 'Erro no processamento');
    }
  }, [inputValue, isProcessingOrTyping, addMessage, sendMessage, enabledTools, addToast]);

  return (
    <div className={`min-h-screen transition-all duration-300 ${
      isDarkMode 
        ? 'bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900' 
        : 'bg-gradient-to-br from-slate-50 via-white to-slate-100'
    }`}>
      
      {/* Background Effects */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        {/* Floating Particles */}
        <div className="absolute inset-0">
          {[...Array(12)].map((_, i) => (
            <div
              key={i}
              className={`absolute w-2 h-2 rounded-full animate-pulse ${
                isDarkMode ? 'bg-blue-400/20' : 'bg-blue-500/10'
              }`}
              style={{
                top: `${Math.random() * 100}%`,
                left: `${Math.random() * 100}%`,
                animationDelay: `${Math.random() * 3}s`,
                animationDuration: `${3 + Math.random() * 2}s`
              }}
            />
          ))}
        </div>

        {/* Grid Pattern */}
        <div className={`absolute inset-0 ${
          isDarkMode ? 'bg-grid-slate-900/[0.02]' : 'bg-grid-white/[0.02]'
        }`}></div>

        {/* MTI Watermark */}
        <div className="absolute inset-0 flex items-center justify-center opacity-25">
          <img
            src={isDarkMode ? "/images/mti.png" : "/images/mti02.png"}
            alt="MTI Background"
            className={`w-96 h-96 object-contain transition-all duration-500 ${
              isDarkMode ? 'filter brightness-0 invert' : ''
            }`}
            onError={(e) => {
              const target = e.target as HTMLImageElement;
              target.style.display = 'none';
            }}
          />
        </div>
      </div>

      {/* Main Content */}
      <div className="relative z-10 flex flex-col h-screen">
        
        {/* Enhanced Header */}
        <ChatHeader 
          onClearChat={handleClearChat}
          isHeaderCollapsed={isHeaderCollapsed}
        />

        {/* Enhanced Messages Area */}
        <main className="flex-1 overflow-hidden">
          <div className="h-full flex flex-col">
            
            {/* Welcome Screen */}
            {showWelcome && (
              <WelcomeScreen />
            )}

            {/* Messages Container - Increased Size */}
            <div className="flex-1 overflow-y-auto px-4 py-6 scrollbar-hide">
              <div className="max-w-6xl mx-auto space-y-6">
                {messages.length === 0 && !showWelcome && (
                  <div className={`text-center p-8 rounded-2xl border-2 ${
                    isDarkMode 
                      ? 'bg-slate-800/60 border-slate-600/40 text-slate-400' 
                      : 'bg-white/60 border-slate-300/40 text-slate-600'
                  }`}>
                    {/* Robot Image */}
                    <div className="w-20 h-20 mx-auto mb-6 rounded-full overflow-hidden border-4 border-blue-500/30 shadow-lg">
                      <img
                        src="/images/up_body.png"
                        alt="AI Assistant"
                        className="w-full h-full object-cover"
                        onError={(e) => {
                          const target = e.target as HTMLImageElement;
                          target.style.display = 'none';
                          // Fallback to icon
                          const parent = target.parentElement;
                          if (parent) {
                            parent.innerHTML = '<div class="w-full h-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center"><svg class="w-10 h-10 text-white" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg></div>';
                          }
                        }}
                      />
                    </div>
                    <h3 className={`text-xl font-bold mb-3 ${
                      isDarkMode ? 'text-white' : 'text-slate-800'
                    }`}>
                      Bem-vindo ao GovTech IA
                    </h3>
                    <p className="text-base mb-4 leading-relaxed">
                      Seu assistente inteligente para informações sobre o Ministério de Tecnologia e Inovação.
                    </p>
                    <div className={`inline-flex items-center space-x-2 px-4 py-2 rounded-lg ${
                      isDarkMode 
                        ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30' 
                        : 'bg-blue-500/10 text-blue-600 border border-blue-500/20'
                    }`}>
                      <Sparkles className="w-4 h-4" />
                      <span className="text-sm font-medium">Digite sua pergunta para começar</span>
                    </div>
                  </div>
                )}
                
                {messages.map((message, index) => (
                  <MessageBubble
                    key={index}
                    message={message}
                    isDarkMode={isDarkMode}
                  />
                ))}
                
                {isProcessingOrTyping && (
                  <div className="group relative flex justify-start mb-8 transition-all duration-300">
                    <div className="max-w-[85%] order-1 transition-all duration-300">
                      <div className="flex items-start space-x-4 flex-row">
                        
                        {/* IA Avatar */}
                        <div className="flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center transition-all duration-300 overflow-hidden shadow-xl border-2 bg-gradient-to-br from-slate-600 via-slate-700 to-slate-800 shadow-slate-500/30 border-slate-500/60">
                          <img 
                            src="/images/up_body.png" 
                            alt="IA Robot Avatar" 
                            className="w-full h-full object-cover rounded-full transition-transform duration-300"
                            onError={(e) => {
                              const target = e.target as HTMLImageElement;
                              target.style.display = 'none';
                              const fallback = target.parentElement?.querySelector('.fallback-icon') as HTMLElement;
                              if (fallback) {
                                fallback.classList.remove('hidden');
                              }
                            }}
                          />
                          <div className="fallback-icon hidden absolute inset-0 bg-gradient-to-br from-slate-600 via-slate-700 to-slate-800 rounded-full flex items-center justify-center">
                            <Bot className="w-6 h-6 text-white" />
                          </div>
                        </div>

                        {/* Processing Animation Container */}
                        <div className="flex-1 text-left">
                          <div className="relative group/message inline-block max-w-full rounded-2xl p-6 transition-all duration-300 border-2 shadow-xl bg-gradient-to-br from-slate-800 via-slate-900 to-slate-800 text-slate-100 shadow-slate-500/30 border-slate-600/40">
                            <ProcessingAnimation
                              steps={processingSteps}
                              enabledTools={(enabledTools || []).map(tool => tool.id)}
                              isFinished={chatState.isFinished || false}
                              isDarkMode={isDarkMode}
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Enhanced Chat Input */}
            <div className="p-4 border-t border-slate-500/20">
              <ChatInput
                value={inputValue}
                onChange={setInputValue}
                onSubmit={handleSendMessage}
                isProcessing={isProcessingOrTyping}
                enabledTools={tools}
                onToggleTool={handleToggleTool}
                isDarkMode={isDarkMode}
              />
            </div>
          </div>
        </main>
      </div>

      {/* Toast Notifications */}
      <Toast />
    </div>
  );
};

export default ChatInterface; 