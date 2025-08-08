import React from 'react';
import { LogOut, Trash2, Download, Upload, Check, Settings, User, Brain } from 'lucide-react';
import { ToolConfig } from '@/hooks/useChatTools';

interface ChatSidebarProps {
  tools: ToolConfig[];
  onToggleTool: (toolId: string) => void;
  onLogout: () => void;
  onClearChat: () => void;
  onExportChat: () => void;
  onImportChat: () => void;
  user: any;
}

const ChatSidebar: React.FC<ChatSidebarProps> = ({
  tools,
  onToggleTool,
  onLogout,
  onClearChat,
  onExportChat,
  onImportChat,
  user,
}) => {
  return (
    <div className="w-full h-full bg-gray-800 text-white p-6 flex flex-col">
      {/* Header */}
      <div className="flex items-center mb-8">
        <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center mr-3">
          <Brain className="w-6 h-6 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">GovTech IA</h2>
          <p className="text-xs text-gray-400">Sistema Inteligente</p>
        </div>
      </div>

      {/* User Profile */}
      <div className="mb-8 p-4 bg-gray-700 rounded-lg">
        <div className="flex items-center">
          <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center mr-4">
            <span className="text-white text-lg font-semibold">
              {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
            </span>
          </div>
          <div className="flex-1">
            <p className="text-sm font-semibold text-white">{user?.full_name || 'Usuário'}</p>
            <p className="text-xs text-gray-400">{user?.email || 'email@exemplo.com'}</p>
            <div className="flex items-center mt-1">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
              <span className="text-xs text-gray-400">Online</span>
            </div>
          </div>
        </div>
      </div>

      {/* AI Tools */}
      <div className="mb-8">
        <div className="flex items-center mb-4">
          <Settings className="w-4 h-4 text-gray-400 mr-2" />
          <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wide">Ferramentas IA</h3>
        </div>
        <div className="space-y-3">
          {tools.map((tool) => (
            <button
              key={tool.id}
              onClick={() => onToggleTool(tool.id)}
              className={`w-full flex items-center p-4 rounded-lg transition-all duration-200 ${
                tool.enabled
                  ? `bg-gradient-to-r ${tool.gradient} text-white shadow-lg`
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              <span className="text-xl mr-4">{tool.icon}</span>
              <span className="text-sm font-medium flex-1 text-left">{tool.name}</span>
              <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                tool.enabled 
                  ? 'bg-white border-white' 
                  : 'border-gray-500 bg-transparent'
              }`}>
                {tool.enabled && <Check className="w-3 h-3 text-gray-900" />}
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Actions */}
      <div className="mb-8">
        <div className="flex items-center mb-4">
          <User className="w-4 h-4 text-gray-400 mr-2" />
          <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wide">Ações</h3>
        </div>
        <div className="space-y-3">
          <button
            onClick={onClearChat}
            className="w-full flex items-center p-4 bg-gray-700 text-gray-300 rounded-lg hover:bg-gray-600 transition-colors"
          >
            <Trash2 className="w-4 h-4 mr-4" />
            <span className="text-sm font-medium">Limpar Chat</span>
          </button>
          <button
            onClick={onExportChat}
            className="w-full flex items-center p-4 bg-gray-700 text-gray-300 rounded-lg hover:bg-gray-600 transition-colors"
          >
            <Download className="w-4 h-4 mr-4" />
            <span className="text-sm font-medium">Exportar Chat</span>
          </button>
          <button
            onClick={onImportChat}
            className="w-full flex items-center p-4 bg-gray-700 text-gray-300 rounded-lg hover:bg-gray-600 transition-colors"
          >
            <Upload className="w-4 h-4 mr-4" />
            <span className="text-sm font-medium">Importar Chat</span>
          </button>
        </div>
      </div>

      {/* Logout */}
      <div className="mt-auto">
        <button
          onClick={onLogout}
          className="w-full flex items-center p-4 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
        >
          <LogOut className="w-4 h-4 mr-4" />
          <span className="text-sm font-medium">Sair</span>
        </button>
      </div>
    </div>
  );
};

export default ChatSidebar;
