import { useState, useCallback } from 'react';

export interface ToolConfig {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  enabled: boolean;
  color: string;
  gradient: string;
}

const TOOLS_CONFIG: ToolConfig[] = [
  {
    id: 'web_search',
    name: 'Busca na Web',
    description: 'Busca informações atualizadas na web para enriquecer as respostas',
    icon: '🌐',
    enabled: false,
    color: 'text-blue-400',
    gradient: 'from-blue-500 to-cyan-600'
  },
  {
    id: 'reflection',
    name: 'Reflexão IA',
    description: 'Permite que a IA pense melhor antes de responder, analisando a pergunta e o contexto de forma estruturada',
    icon: '🧠',
    enabled: false,
    color: 'text-purple-400',
    gradient: 'from-purple-500 to-pink-600'
  }
];

export const useChatTools = () => {
  const [tools, setTools] = useState<ToolConfig[]>(TOOLS_CONFIG);

  const toggleTool = useCallback((toolId: string) => {
    setTools(prev => prev.map(tool => 
      tool.id === toolId ? { ...tool, enabled: !tool.enabled } : tool
    ));
  }, []);

  const getEnabledTools = useCallback(() => {
    return tools.filter(tool => tool.enabled);
  }, [tools]);

  return { 
    tools, 
    toggleTool, 
    getEnabledTools 
  };
};
