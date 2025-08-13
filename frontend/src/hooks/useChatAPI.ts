import { useState, useCallback } from 'react';
import { ChatMessage } from '@/lib/chatStorage';
import { ToolConfig } from './useChatTools';
import apiClient from '@/lib/api';
import { ChatRequest } from '@/types/api';

export const useChatAPI = () => {
  const [isProcessing, setIsProcessing] = useState(false);

  const sendMessage = useCallback(async (
    message: string, 
    enabledTools: ToolConfig[]
  ): Promise<ChatMessage> => {
    setIsProcessing(true);

    try {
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

      // Usar o cliente API em vez de fetch direto
      const request: ChatRequest = {
        pergunta: message,
        session_id: sessionId,
        use_web_search: useWebSearch,
        use_reflection: useReflection,
      };

      const data = await apiClient.chatMulti(request);
      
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
