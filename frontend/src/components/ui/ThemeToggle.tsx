import React, { useCallback } from 'react';
import { Sun, Moon } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';

const ThemeToggle: React.FC = () => {
  const { isDarkMode, toggleTheme } = useAuth();

  const handleThemeToggle = useCallback(() => {
    console.log('🎨 Toggle theme clicked, current isDarkMode:', isDarkMode);
    toggleTheme();
  }, [isDarkMode, toggleTheme]);

  return (
    <button
      onClick={handleThemeToggle}
      className={`p-2 rounded-xl transition-all duration-300 hover:scale-110 ${
        isDarkMode 
          ? 'bg-slate-700/60 text-yellow-400 hover:bg-slate-600/60' 
          : 'bg-slate-200/60 text-slate-600 hover:bg-slate-300/60'
      }`}
      title="Alternar tema"
    >
      {isDarkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
    </button>
  );
};

export default ThemeToggle;
