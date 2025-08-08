import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { clearAllTokens } from '@/lib/keycloak';
import TechLoadingSpinner from '@/components/ui/TechLoadingSpinner';
import ChatSidebar from './ChatSidebar';
import MessageBubble from './MessageBubble';
import ChatInput from './ChatInput';
import ProcessingAnimation from './ProcessingAnimation';
import { useChatTools } from '@/hooks/useChatTools';
import { useChatSession } from '@/hooks/useChatSession';
import { useChatAPI } from '@/hooks/useChatAPI';
import { PROCESSING_STEPS } from '@/constants/chatConstants';

const ChatInterface: React.FC = () => {
  const [inputValue, setInputValue] = useState('');
  const [processingSteps, setProcessingSteps] = useState(PROCESSING_STEPS);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { tools, toggleTool, getEnabledTools } = useChatTools();
  const { messages, addMessage, clearMessages, exportChat, importChat } = useChatSession();
  const { isProcessing, sendMessage } = useChatAPI();

  useEffect(() => {
    const checkAuth = () => {
      if (!user) {
        clearAllTokens();
        navigate('/');
      }
    };

    const interval = setInterval(checkAuth, 300000);
    return () => clearInterval(interval);
  }, [user, navigate]);

  useEffect(() => {
    if (messagesContainerRef.current) {
      messagesContainerRef.current.scrollTop = messagesContainerRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isProcessing) return;

    const userMessage = {
      id: Date.now().toString(),
      text: inputValue,
      isUser: true,
      timestamp: new Date(),
    };

    addMessage(userMessage);
    setInputValue('');
    
    setProcessingSteps(PROCESSING_STEPS.map(step => ({
      ...step,
      completed: false
    })));

    const enabledTools = getEnabledTools();
    const assistantMessage = await sendMessage(inputValue, enabledTools);
    addMessage(assistantMessage);

    setProcessingSteps(PROCESSING_STEPS.map(step => ({
      ...step,
      completed: false
    })));
  };

  const handleLogout = async () => {
    try {
      console.log('🚪 Iniciando processo de logout...');
      await logout();
      console.log('✅ Logout concluído, redirecionando...');
      navigate('/');
    } catch (error) {
      console.error('❌ Erro no logout:', error);
      // Mesmo com erro, redirecionar para a home
      console.log('🔄 Redirecionando mesmo com erro...');
      navigate('/');
    }
  };

  if (!user) {
    return <TechLoadingSpinner />;
  }

  return (
    <div className="flex h-screen bg-gray-900">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'block' : 'hidden'} lg:block lg:w-80 bg-gray-800 border-r border-gray-700`}>
        <ChatSidebar
          tools={tools}
          onToggleTool={toggleTool}
          onLogout={handleLogout}
          onClearChat={clearMessages}
          onExportChat={exportChat}
          onImportChat={importChat}
          user={user}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-gray-800 border-b border-gray-700 p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="lg:hidden p-2 rounded bg-gray-700 hover:bg-gray-600 text-white"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              </button>
              <div>
                <h1 className="text-xl font-bold text-white">IA-MARKDOWN</h1>
                <p className="text-sm text-gray-400">Sistema de IA para MTI</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <span className="text-sm text-gray-400">Online</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                  <span className="text-white text-sm font-medium">
                    {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
                  </span>
                </div>
                <span className="text-sm text-gray-300">{user?.full_name || 'Usuário'}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Messages Area */}
        <div 
          ref={messagesContainerRef}
          className="flex-1 overflow-y-auto p-4"
        >
          <div className="max-w-4xl mx-auto space-y-4">
            {messages.length === 0 && (
              <div className="text-center py-12">
                <div className="w-16 h-16 bg-blue-600/20 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-2xl">🧠</span>
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">Bem-vindo ao IA-MARKDOWN</h3>
                <p className="text-gray-400 max-w-md mx-auto">
                  Faça perguntas sobre documentação, processos ou qualquer assunto relacionado ao MTI.
                  Nossa IA está pronta para ajudar!
                </p>
              </div>
            )}
            
            {messages.map((message) => (
              <MessageBubble key={message.id} message={message} />
            ))}
            
            {isProcessing && (
              <ProcessingAnimation steps={processingSteps} />
            )}
            
            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="bg-gray-800 border-t border-gray-700 p-4">
          <div className="max-w-4xl mx-auto">
            <ChatInput
              value={inputValue}
              onChange={setInputValue}
              onSubmit={handleSendMessage}
              isProcessing={isProcessing}
              enabledTools={getEnabledTools()}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface; 