import React from 'react';
import { Trash2 } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';

interface ClearChatButtonProps {
  onClearChat: () => void;
}

const ClearChatButton: React.FC<ClearChatButtonProps> = ({ onClearChat }) => {
  const { isDarkMode } = useAuth();

  return (
    <button
      onClick={onClearChat}
      className={`group flex items-center space-x-2 px-3 sm:px-4 py-2 rounded-xl transition-all duration-300 hover:scale-105 border shadow-md hover:shadow-lg ${
        isDarkMode
          ? 'bg-red-500/20 hover:bg-red-500/30 text-red-400 hover:text-red-300 border-red-500/30'
          : 'bg-red-500/10 hover:bg-red-500/20 text-red-500 hover:text-red-600 border-red-400/50'
      }`}
      title="Limpar conversa"
    >
      <Trash2 className="w-4 h-4 transition-transform duration-300 group-hover:rotate-12" />
      <span className="font-medium hidden sm:inline">Limpar</span>
    </button>
  );
};

export default ClearChatButton;
