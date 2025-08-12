import React from 'react';
import { useAuth } from '../../contexts/AuthContext';

const UserInfo: React.FC = () => {
  const { user, isDarkMode } = useAuth();

  return (
    <div className={`flex items-center space-x-2 px-3 py-2 rounded-xl transition-all duration-300 ${
      isDarkMode 
        ? 'bg-slate-700/60 border border-slate-600/50' 
        : 'bg-slate-200/60 border border-slate-300/50'
    }`}>
      <div className={`w-8 h-8 sm:w-10 sm:h-10 rounded-full flex items-center justify-center text-sm font-semibold ${
        isDarkMode 
          ? 'bg-blue-500 text-white' 
          : 'bg-blue-500 text-white'
      }`}>
        {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
      </div>
      <div className="hidden sm:block">
        <span className={`text-sm font-medium ${
          isDarkMode ? 'text-slate-300' : 'text-slate-700'
        }`}>
          {user?.full_name || user?.email || 'Usuário'}
        </span>
      </div>
    </div>
  );
};

export default UserInfo;
