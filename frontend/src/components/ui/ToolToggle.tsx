import React from 'react';
import { Globe, Brain } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';

interface ToolToggleProps {
  toolId: string;
  isEnabled: boolean;
  onToggle: (toolId: string) => void;
}

const ToolToggle: React.FC<ToolToggleProps> = ({ toolId, isEnabled, onToggle }) => {
  const { isDarkMode } = useAuth();

  const getToolInfo = (id: string) => {
    switch (id) {
      case 'web_search':
        return {
          icon: Globe,
          name: 'Busca Web',
          description: 'Buscar informações na internet',
          color: isDarkMode ? 'text-green-400' : 'text-green-600',
          bgColor: isDarkMode ? 'bg-green-500/20' : 'bg-green-500/10',
          borderColor: isDarkMode ? 'border-green-500/30' : 'border-green-400/50'
        };
      case 'reflection':
        return {
          icon: Brain,
          name: 'Reflexão IA',
          description: 'Processamento com reflexão',
          color: isDarkMode ? 'text-blue-400' : 'text-blue-600',
          bgColor: isDarkMode ? 'bg-blue-500/20' : 'bg-blue-500/10',
          borderColor: isDarkMode ? 'border-blue-500/30' : 'border-blue-400/50'
        };
      default:
        return {
          icon: Globe,
          name: 'Ferramenta',
          description: 'Ferramenta de processamento',
          color: isDarkMode ? 'text-gray-400' : 'text-gray-600',
          bgColor: isDarkMode ? 'bg-gray-500/20' : 'bg-gray-500/10',
          borderColor: isDarkMode ? 'border-gray-500/30' : 'border-gray-400/50'
        };
    }
  };

  const toolInfo = getToolInfo(toolId);
  const IconComponent = toolInfo.icon;

  return (
    <button
      onClick={() => onToggle(toolId)}
      className={`group flex items-center space-x-3 p-3 rounded-xl transition-all duration-300 hover:scale-105 border-2 ${
        isEnabled
          ? `${toolInfo.bgColor} ${toolInfo.borderColor}`
          : isDarkMode
            ? 'bg-slate-800/40 border-slate-600/30 hover:border-slate-500/50'
            : 'bg-white/40 border-slate-300/30 hover:border-slate-400/50'
      }`}
      title={`${toolInfo.name} - ${toolInfo.description}`}
    >
      <IconComponent className={`w-5 h-5 transition-all duration-300 ${
        isEnabled ? toolInfo.color : isDarkMode ? 'text-slate-400' : 'text-slate-500'
      }`} />
      <div className="text-left">
        <div className={`text-sm font-medium ${
          isEnabled 
            ? isDarkMode ? 'text-white' : 'text-slate-800'
            : isDarkMode ? 'text-slate-400' : 'text-slate-600'
        }`}>
          {toolInfo.name}
        </div>
        <div className={`text-xs ${
          isEnabled 
            ? isDarkMode ? 'text-slate-300' : 'text-slate-600'
            : isDarkMode ? 'text-slate-500' : 'text-slate-500'
        }`}>
          {toolInfo.description}
        </div>
      </div>
    </button>
  );
};

export default ToolToggle;
