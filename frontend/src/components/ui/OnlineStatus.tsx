import React from 'react';
import { useAuth } from '../../contexts/AuthContext';

const OnlineStatus: React.FC = () => {
  const { isDarkMode } = useAuth();

  return (
    <div className={`flex items-center space-x-2 px-3 py-2 rounded-xl transition-all duration-300 ${
      isDarkMode 
        ? 'bg-green-500/20 border border-green-400/30' 
        : 'bg-green-500/10 border border-green-400/30'
    }`}>
      <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
      <span className={`text-sm font-medium ${
        isDarkMode ? 'text-green-300' : 'text-green-700'
      }`}>
        Online
      </span>
    </div>
  );
};

export default OnlineStatus;
