import React, { useState, useEffect, useRef } from 'react';
import { X, CheckCircle, AlertCircle, Info, AlertTriangle } from 'lucide-react';

export interface ToastProps {
  id: string;
  type: 'success' | 'error' | 'info' | 'warning';
  title: string;
  message?: string;
  duration?: number;
  onClose: (id: string) => void;
  isDarkMode?: boolean;
}

const Toast: React.FC<ToastProps> = ({
  id,
  type,
  title,
  message,
  duration = 5000,
  onClose,
  isDarkMode = true
}) => {
  const [isVisible, setIsVisible] = useState(false);
  const [isLeaving, setIsLeaving] = useState(false);
  const timeoutRef = useRef<NodeJS.Timeout | null>(null);

  const getIcon = () => {
    switch (type) {
      case 'success':
        return <CheckCircle className="w-5 h-5 text-green-400" />;
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-400" />;
      case 'warning':
        return <AlertTriangle className="w-5 h-5 text-yellow-400" />;
      case 'info':
        return <Info className="w-5 h-5 text-blue-400" />;
      default:
        return <Info className="w-5 h-5 text-blue-400" />;
    }
  };

  const getColors = () => {
    switch (type) {
      case 'success':
        return {
          bg: isDarkMode ? 'bg-green-500/10' : 'bg-green-500/5',
          border: isDarkMode ? 'border-green-500/30' : 'border-green-400/50',
          text: isDarkMode ? 'text-green-300' : 'text-green-700'
        };
      case 'error':
        return {
          bg: isDarkMode ? 'bg-red-500/10' : 'bg-red-500/5',
          border: isDarkMode ? 'border-red-500/30' : 'border-red-400/50',
          text: isDarkMode ? 'text-red-300' : 'text-red-700'
        };
      case 'warning':
        return {
          bg: isDarkMode ? 'bg-yellow-500/10' : 'bg-yellow-500/5',
          border: isDarkMode ? 'border-yellow-500/30' : 'border-yellow-400/50',
          text: isDarkMode ? 'text-yellow-300' : 'text-yellow-700'
        };
      case 'info':
        return {
          bg: isDarkMode ? 'bg-blue-500/10' : 'bg-blue-500/5',
          border: isDarkMode ? 'border-blue-500/30' : 'border-blue-400/50',
          text: isDarkMode ? 'text-blue-300' : 'text-blue-700'
        };
      default:
        return {
          bg: isDarkMode ? 'bg-blue-500/10' : 'bg-blue-500/5',
          border: isDarkMode ? 'border-blue-500/30' : 'border-blue-400/50',
          text: isDarkMode ? 'text-blue-300' : 'text-blue-700'
        };
    }
  };

  const colors = getColors();

  const handleClose = () => {
    setIsLeaving(true);
    setTimeout(() => {
      onClose(id);
    }, 300);
  };

  useEffect(() => {
    // Show toast after a small delay
    const showTimer = setTimeout(() => {
      setIsVisible(true);
    }, 100);

    // Auto-hide after duration
    if (duration > 0) {
      timeoutRef.current = setTimeout(() => {
        handleClose();
      }, duration);
    }

    return () => {
      clearTimeout(showTimer);
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
      }
    };
  }, [duration, id]);

  return (
    <div
      className={`fixed top-4 right-4 z-50 max-w-sm w-full transform transition-all duration-300 ease-out ${
        isVisible && !isLeaving
          ? 'translate-x-0 opacity-100 scale-100'
          : 'translate-x-full opacity-0 scale-95'
      }`}
    >
      <div
        className={`relative p-4 rounded-xl border-2 shadow-xl backdrop-blur-xl ${
          isDarkMode
            ? 'bg-slate-800/95 border-slate-600/50'
            : 'bg-white/95 border-slate-300/50'
        } ${colors.bg} ${colors.border}`}
      >
        {/* Progress bar */}
        {duration > 0 && (
          <div className="absolute top-0 left-0 right-0 h-1 bg-slate-600/20 rounded-t-xl overflow-hidden">
            <div
              className={`h-full transition-all duration-300 ease-linear ${
                type === 'success' ? 'bg-green-400' :
                type === 'error' ? 'bg-red-400' :
                type === 'warning' ? 'bg-yellow-400' :
                'bg-blue-400'
              }`}
              style={{
                width: isLeaving ? '0%' : '100%',
                transitionDuration: `${duration}ms`
              }}
            />
          </div>
        )}

        <div className="flex items-start space-x-3">
          {/* Icon */}
          <div className="flex-shrink-0 mt-0.5">
            {getIcon()}
          </div>

          {/* Content */}
          <div className="flex-1 min-w-0">
            <h4 className={`text-sm font-semibold ${colors.text}`}>
              {title}
            </h4>
            {message && (
              <p className={`text-xs mt-1 ${
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              }`}>
                {message}
              </p>
            )}
          </div>

          {/* Close button */}
          <button
            onClick={handleClose}
            className={`flex-shrink-0 p-1 rounded-lg transition-all duration-200 hover:scale-110 ${
              isDarkMode
                ? 'text-slate-400 hover:text-slate-300 hover:bg-slate-700/50'
                : 'text-slate-500 hover:text-slate-700 hover:bg-slate-200/50'
            }`}
            aria-label="Fechar notificação"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default Toast; 