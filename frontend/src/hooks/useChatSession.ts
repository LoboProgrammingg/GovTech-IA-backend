import { useState, useEffect, useCallback, useRef } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import chatStorage, { ChatMessage } from '@/lib/chatStorage';

export const useChatSession = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sessionId, setSessionId] = useState<string>('');
  const [isInitialized, setIsInitialized] = useState(false);
  const { user } = useAuth();
  const initializedRef = useRef(false);

  const initializeSession = useCallback(async () => {
    const activeSession = await chatStorage.getActiveSession();
    if (activeSession) {
      setSessionId(activeSession.sessionId);
      const sessionMessages = await chatStorage.getActiveSessionMessages();
      setMessages(sessionMessages);
    } else {
      const newSessionId = chatStorage.getOrCreateActiveSession(
        String(user?.id || 'anonymous'), 
        user?.email || ''
      );
      setSessionId(newSessionId);
      setMessages([]);
    }

    // Só adiciona mensagem de boas-vindas se não há mensagens E não foi inicializado antes
    const currentMessages = await chatStorage.getActiveSessionMessages();
    if (currentMessages.length === 0 && !initializedRef.current) {
      const welcomeMessage: ChatMessage = {
        id: `welcome-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        text: 'Olá! Sou o assistente IA do sistema GovTech IA. Como posso ajudá-lo hoje com informações sobre documentação, processos ou qualquer assunto relacionado ao MTI?',
        isUser: false,
        timestamp: new Date(),
      };
      setMessages([welcomeMessage]);
      chatStorage.addMessage(welcomeMessage);
      initializedRef.current = true;
      setIsInitialized(true);
    }
  }, [user?.id, user?.email]);

  const addMessage = useCallback((message: ChatMessage) => {
    // Garantir que a mensagem tenha um ID único
    const messageWithId = message.id ? message : {
      ...message,
      id: `msg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
    };
    
    setMessages(prev => {
      // Verificar se a mensagem já existe para evitar duplicação
      const existingMessage = prev.find(m => m.id === messageWithId.id);
      if (existingMessage) {
        console.warn('⚠️ Mensagem duplicada detectada:', messageWithId.id);
        return prev;
      }
      return [...prev, messageWithId];
    });
    
    chatStorage.addMessage(messageWithId);
  }, []);

  const clearMessages = useCallback(() => {
    chatStorage.clearActiveSession();
    setMessages([]);
    initializedRef.current = false;
    setIsInitialized(false); // Reset para permitir nova mensagem de boas-vindas
  }, []);

  useEffect(() => {
    if (user && !initializedRef.current) {
      initializeSession();
    }
  }, [user, initializeSession]);

  return {
    messages,
    sessionId,
    addMessage,
    clearMessages,
  };
};
