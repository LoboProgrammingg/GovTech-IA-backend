import React from 'react';
import { Trash2 } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import ThemeToggle from './ThemeToggle';
import ClearChatButton from './ClearChatButton';
import OnlineStatus from './OnlineStatus';
import UserInfo from './UserInfo';

interface ChatHeaderProps {
  onClearChat: () => void;
  isHeaderCollapsed: boolean;
}

const ChatHeader: React.FC<ChatHeaderProps> = ({ onClearChat, isHeaderCollapsed }) => {
  const { isDarkMode } = useAuth();

  return (
    <header
      className={`sticky top-0 z-50 transition-all duration-300 ${
        isHeaderCollapsed ? 'py-2' : 'py-4'
      } ${
        isDarkMode 
          ? 'bg-slate-800/80 backdrop-blur-xl border-b border-slate-700/50' 
          : 'bg-white/80 backdrop-blur-xl border-b border-slate-200/50'
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between">
          
          {/* Action Buttons */}
          <div className="flex items-center space-x-2 sm:space-x-3">
            <ClearChatButton onClearChat={onClearChat} />
          </div>

          {/* Logo and Title */}
          <div className="flex-1 flex justify-center">
            <div className="flex items-center space-x-3 sm:space-x-4">
              <img
                src={isDarkMode ? "/images/mti.png" : "/images/mti02.png"}
                alt="MTI Logo"
                className="w-16 h-16 sm:w-20 sm:h-20 object-contain transition-all duration-300"
                onError={(e) => {
                  const target = e.target as HTMLImageElement;
                  target.style.display = 'none';
                }}
              />
              <div>
                <h1 className={`text-2xl sm:text-3xl font-bold transition-all duration-300 ${
                  isDarkMode ? 'text-white' : 'text-slate-800'
                }`}>
                  GovTech IA
                </h1>
                <p className={`text-sm transition-all duration-300 ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  Assistente Inteligente do MTI
                </p>
              </div>
            </div>
          </div>

          {/* Online Status and User Info */}
          <div className="flex items-center space-x-4">
            <OnlineStatus />
            <UserInfo />
            <ThemeToggle />
          </div>
        </div>
      </div>
    </header>
  );
};

export default ChatHeader; 