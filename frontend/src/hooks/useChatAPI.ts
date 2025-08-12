import { useState, useCallback } from 'react';
import { getToken } from '@/lib/keycloak';
import { ChatMessage } from '@/lib/chatStorage';
import { ToolConfig } from './useChatTools';

export const useChatAPI = () => {
  const [isProcessing, setIsProcessing] = useState(false);

  const sendMessage = useCallback(async (
    message: string, 
    enabledTools: ToolConfig[]
  ): Promise<ChatMessage> => {
    setIsProcessing(true);

    try {
      const token = getToken();
      if (!token) {
        throw new Error('Token não encontrado');
      }

      // Gerar session_id único
      const sessionId = `session_${Date.now()}_${Math.random().toString(36).substring(2, 15)}`;

      // Verificar se as ferramentas estão habilitadas
      const useWebSearch = enabledTools.some(tool => tool.id === 'web_search' && tool.enabled);
      const useReflection = enabledTools.some(tool => tool.id === 'reflection' && tool.enabled);

      console.log('Enviando mensagem:', {
        message,
        sessionId,
        useWebSearch,
        useReflection,
        enabledTools
      });

      const response = await fetch('/api/v1/chat/multi', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          pergunta: message,
          session_id: sessionId,
          use_web_search: useWebSearch,
          use_reflection: useReflection,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        console.error('Erro na resposta da API:', errorData);
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      console.log('Resposta da API:', data);
      
      return {
        id: (Date.now() + 1).toString(),
        text: data.resposta || 'Resposta vazia recebida da API',
        isUser: false,
        timestamp: new Date(),
      };
    } catch (error) {
      console.error('Erro ao enviar mensagem:', error);
      return {
        id: (Date.now() + 1).toString(),
        text: 'Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente.',
        isUser: false,
        timestamp: new Date(),
      };
    } finally {
      setIsProcessing(false);
    }
  }, []);

  return {
    isProcessing,
    sendMessage,
  };
};
