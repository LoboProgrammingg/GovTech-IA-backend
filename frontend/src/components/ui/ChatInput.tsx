import React, { useState, useCallback, useRef, useEffect } from 'react';
import { Send, Search, Brain, Sparkles } from 'lucide-react';

interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  isProcessing: boolean;
  enabledTools: any[];
  onToggleTool?: (toolId: string) => void;
  isDarkMode?: boolean;
}

const ChatInput: React.FC<ChatInputProps> = ({
  value,
  onChange,
  onSubmit,
  isProcessing,
  enabledTools,
  onToggleTool,
  isDarkMode = true
}) => {
  const [isFocused, setIsFocused] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const hasWebSearch = (enabledTools || []).some(tool => tool.id === 'web_search');
  const hasReflection = (enabledTools || []).some(tool => tool.id === 'reflection');
  const isWebSearchEnabled = (enabledTools || []).some(tool => tool.id === 'web_search' && tool.enabled);
  const isReflectionEnabled = (enabledTools || []).some(tool => tool.id === 'reflection' && tool.enabled);

  const handleKeyPress = useCallback((e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSubmit();
    }
  }, [onSubmit]);

  // Enhanced auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      const newHeight = Math.min(textareaRef.current.scrollHeight, 80); // Reduced max height
      textareaRef.current.style.height = `${newHeight}px`;
    }
  }, [value]);

  // Typing indicator
  useEffect(() => {
    if (value.length > 0 && !isTyping) {
      setIsTyping(true);
    } else if (value.length === 0 && isTyping) {
      setIsTyping(false);
    }
  }, [value, isTyping]);

  return (
    <div className="relative max-w-3xl mx-auto">
      
      {/* Enhanced Input Area - Reduced Size */}
      <div className={`relative backdrop-blur-xl rounded-xl p-3 border-2 transition-all duration-300 ease-out shadow-lg ${
        isDarkMode
          ? 'bg-slate-800/60 border-slate-600/40'
          : 'bg-white/60 border-slate-300/40'
      } ${
        isFocused
          ? isDarkMode
            ? 'border-blue-500/60 shadow-lg shadow-blue-500/20'
            : 'border-blue-500/60 shadow-lg shadow-blue-500/20'
          : ''
      } ${
        isTyping
          ? 'scale-[1.01]'
          : 'scale-100'
      }`}>
        
        {/* Enhanced Textarea - Compact */}
        <div className="relative z-10 flex items-end space-x-2">
          <div className="flex-1 relative">
            <textarea
              ref={textareaRef}
              value={value}
              onChange={(e) => onChange(e.target.value)}
              onKeyPress={handleKeyPress}
              onFocus={() => setIsFocused(true)}
              onBlur={() => setIsFocused(false)}
              placeholder="Digite sua pergunta sobre o MTI..."
              className={`w-full bg-transparent resize-none focus:outline-none transition-all duration-300 ease-out text-sm leading-relaxed min-h-[36px] max-h-[80px] overflow-hidden ${
                isDarkMode
                  ? 'text-white placeholder-slate-400'
                  : 'text-slate-800 placeholder-slate-500'
              }`}
              rows={1}
              disabled={isProcessing}
              style={{
                minHeight: '36px',
                maxHeight: '80px',
                lineHeight: '1.4',
                paddingTop: '6px',
                paddingBottom: '6px',
                boxSizing: 'border-box'
              }}
            />
            
            {/* Typing indicator - Smaller */}
            {isTyping && (
              <div className="absolute -bottom-1 left-0 flex items-center space-x-1">
                <div className="flex space-x-1">
                  <div className={`w-1 h-1 rounded-full animate-bounce ${
                    isDarkMode ? 'bg-blue-400' : 'bg-blue-600'
                  }`} style={{ animationDelay: '0ms' }}></div>
                  <div className={`w-1 h-1 rounded-full animate-bounce ${
                    isDarkMode ? 'bg-blue-400' : 'bg-blue-600'
                  }`} style={{ animationDelay: '150ms' }}></div>
                  <div className={`w-1 h-1 rounded-full animate-bounce ${
                    isDarkMode ? 'bg-blue-400' : 'bg-blue-600'
                  }`} style={{ animationDelay: '300ms' }}></div>
                </div>
              </div>
            )}
          </div>
          
          {/* Enhanced Send Button - Smaller */}
          <button
            onClick={onSubmit}
            disabled={isProcessing || !value.trim()}
            className={`group p-2 rounded-lg transition-all duration-300 ease-out disabled:opacity-50 disabled:cursor-not-allowed shadow-lg border-2 ${
              value.trim() && !isProcessing
                ? 'bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white border-blue-400/50 hover:border-blue-300/50 hover:scale-105 hover:shadow-xl'
                : isDarkMode
                  ? 'bg-slate-700/60 text-slate-400 border-slate-600/60'
                  : 'bg-slate-300/60 text-slate-500 border-slate-400/60'
            }`}
            title="Enviar mensagem"
          >
            {isProcessing ? (
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <Send className="w-4 h-4 transition-transform duration-300 group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
            )}
          </button>
        </div>

        {/* Quick Actions Bar - Compact */}
        <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-500/20">
          <div className="flex items-center space-x-2">
            {/* Espaço reservado para futuras funcionalidades */}
          </div>

          {/* Character Counter - Smaller */}
          <div className={`text-xs font-medium transition-all duration-300 ${
            value.length > 1000
              ? 'text-red-400'
              : value.length > 500
                ? 'text-yellow-400'
                : isDarkMode
                  ? 'text-slate-400'
                  : 'text-slate-500'
          }`}>
            {value.length}/2000
          </div>
        </div>
      </div>
      
      {/* Enhanced AI Tools - Compact */}
      <div className="flex items-center justify-center space-x-2 mt-3">
        
        {/* Enhanced Web Search - Smaller */}
        {hasWebSearch && (
          <button
            onClick={() => onToggleTool?.('web_search')}
            className={`group flex items-center space-x-1.5 px-3 py-1.5 rounded-lg transition-all duration-300 hover:scale-105 shadow-lg border-2 ${
              isWebSearchEnabled
                ? 'bg-gradient-to-r from-green-500 to-green-600 text-white border-green-400/50 shadow-green-500/20'
                : isDarkMode
                  ? 'bg-slate-700/60 text-green-200 border-slate-600/60 hover:border-green-500/40 hover:bg-slate-600/60'
                  : 'bg-slate-200/60 text-green-600 border-slate-300/60 hover:border-green-500/40 hover:bg-slate-300/60'
            }`}
            title={isWebSearchEnabled ? 'Desativar busca na web' : 'Ativar busca na web'}
            disabled={isProcessing}
          >
            <Search className="w-3.5 h-3.5 transition-transform duration-300 group-hover:scale-110" />
            <span className="font-medium text-xs">Busca Web</span>
            {isWebSearchEnabled && (
              <div className="w-1.5 h-1.5 bg-white rounded-full animate-pulse"></div>
            )}
          </button>
        )}
        
        {/* Enhanced AI Reflection - Smaller */}
        {hasReflection && (
          <button
            onClick={() => onToggleTool?.('reflection')}
            className={`group flex items-center space-x-1.5 px-3 py-1.5 rounded-lg transition-all duration-300 hover:scale-105 shadow-lg border-2 ${
              isReflectionEnabled
                ? 'bg-gradient-to-r from-purple-500 to-purple-600 text-white border-purple-400/50 shadow-purple-500/20'
                : isDarkMode
                  ? 'bg-slate-700/60 text-purple-200 border-slate-600/60 hover:border-purple-500/40 hover:bg-slate-600/60'
                  : 'bg-slate-200/60 text-purple-600 border-slate-300/60 hover:border-purple-500/40 hover:bg-slate-300/60'
            }`}
            title={isReflectionEnabled ? 'Desativar reflexão IA' : 'Ativar reflexão IA'}
            disabled={isProcessing}
          >
            <Brain className="w-3.5 h-3.5 transition-transform duration-300 group-hover:scale-110" />
            <span className="font-medium text-xs">Reflexão IA</span>
            {isReflectionEnabled && (
              <div className="w-1.5 h-1.5 bg-white rounded-full animate-pulse"></div>
            )}
          </button>
        )}

        {/* AI Status Indicator - Smaller */}
        <div className={`flex items-center space-x-1.5 px-2 py-1.5 rounded-lg border-2 ${
          isDarkMode
            ? 'bg-slate-700/60 border-slate-600/60'
            : 'bg-slate-200/60 border-slate-300/60'
        }`}>
          <Sparkles className={`w-3.5 h-3.5 ${
            isProcessing ? 'animate-spin text-blue-400' : 'text-green-400'
          }`} />
          <span className={`text-xs font-medium ${
            isDarkMode ? 'text-slate-300' : 'text-slate-600'
          }`}>
            {isProcessing ? 'Processando...' : 'IA Ativa'}
          </span>
        </div>
      </div>
    </div>
  );
};

export default ChatInput;
