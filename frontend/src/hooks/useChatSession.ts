import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import chatStorage, { ChatMessage } from '@/lib/chatStorage';

export const useChatSession = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sessionId, setSessionId] = useState<string>('');
  const [isInitialized, setIsInitialized] = useState(false);
  const { user } = useAuth();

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
    if (currentMessages.length === 0 && !isInitialized) {
      const welcomeMessage: ChatMessage = {
        id: 'welcome',
        text: 'Olá! Sou o assistente IA do sistema IA-MARKDOWN. Como posso ajudá-lo hoje?',
        isUser: false,
        timestamp: new Date(),
      };
      setMessages([welcomeMessage]);
      chatStorage.addMessage(welcomeMessage);
      setIsInitialized(true);
    }
  }, [user?.id, user?.email, isInitialized]);

  const addMessage = useCallback((message: ChatMessage) => {
    setMessages(prev => [...prev, message]);
    chatStorage.addMessage(message);
  }, []);

  const clearMessages = useCallback(() => {
    chatStorage.clearActiveSession();
    setMessages([]);
    setIsInitialized(false); // Reset para permitir nova mensagem de boas-vindas
  }, []);

  const exportChat = useCallback(() => {
    const chatData = {
      sessionId,
      messages,
      exportDate: new Date().toISOString(),
    };
    
    const blob = new Blob([JSON.stringify(chatData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `chat-export-${sessionId}-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [sessionId, messages]);

  const importChat = useCallback(() => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file) {
        try {
          const text = await file.text();
          const chatData = JSON.parse(text);
          if (chatData.messages) {
            setMessages(chatData.messages);
            chatStorage.clearActiveSession();
            for (const message of chatData.messages) {
              chatStorage.addMessage(message);
            }
            setIsInitialized(true); // Marca como inicializado após importar
          }
        } catch (error) {
          console.error('Erro ao importar chat:', error);
        }
      }
    };
    input.click();
  }, []);

  useEffect(() => {
    if (user) {
      initializeSession();
    }
  }, [user, initializeSession]);

  return {
    messages,
    sessionId,
    addMessage,
    clearMessages,
    exportChat,
    importChat,
  };
};
