import React from 'react';
import { Send, Sparkles } from 'lucide-react';
import { ToolConfig } from '@/hooks/useChatTools';

interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  isProcessing: boolean;
  enabledTools: ToolConfig[];
}

const ChatInput: React.FC<ChatInputProps> = ({
  value,
  onChange,
  onSubmit,
  isProcessing,
  enabledTools,
}) => {
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (!isProcessing && value.trim()) {
        onSubmit();
      }
    }
  };

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      {/* Active Tools */}
      {enabledTools.length > 0 && (
        <div className="flex items-center mb-3 space-x-2">
          <Sparkles className="w-4 h-4 text-blue-400" />
          <span className="text-xs text-gray-400">Ferramentas ativas:</span>
          <div className="flex flex-wrap gap-2">
            {enabledTools.map((tool) => (
              <span
                key={tool.id}
                className={`text-xs px-2 py-1 rounded-full ${tool.color} bg-gray-700`}
              >
                {tool.name}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Input Area */}
      <div className="flex items-end space-x-3">
        <div className="flex-1">
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Digite sua pergunta sobre documentação, processos ou qualquer assunto relacionado ao MTI..."
            className="w-full bg-gray-700 text-white placeholder-gray-400 rounded-lg p-3 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 border border-gray-600"
            rows={3}
            disabled={isProcessing}
          />
        </div>
        
        <button
          onClick={onSubmit}
          disabled={isProcessing || !value.trim()}
          className="bg-blue-600 text-white p-3 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <Send className="w-5 h-5" />
        </button>
      </div>

      {/* Processing Indicator */}
      {isProcessing && (
        <div className="mt-3 flex items-center space-x-2 text-sm text-gray-400">
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
          <span>Processando sua pergunta...</span>
        </div>
      )}
    </div>
  );
};

export default ChatInput;
