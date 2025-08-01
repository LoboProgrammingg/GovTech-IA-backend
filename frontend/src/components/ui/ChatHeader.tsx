import React from 'react';
import {
  Brain,
  Settings,
  Search,
  Filter,
  MoreVertical,
  Wifi,
  Battery,
  SignalHigh,
} from 'lucide-react';

interface ChatHeaderProps {
  title: string;
  subtitle?: string;
  status?: 'online' | 'offline' | 'away' | 'busy';
  onSettingsClick?: () => void;
  onSearchClick?: () => void;
  onFilterClick?: () => void;
  onMoreClick?: () => void;
}

const ChatHeader: React.FC<ChatHeaderProps> = ({
  title,
  subtitle,
  status = 'online',
  onSettingsClick,
  onSearchClick,
  onFilterClick,
  onMoreClick,
}) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'online':
        return 'bg-green-400';
      case 'away':
        return 'bg-yellow-400';
      case 'busy':
        return 'bg-red-400';
      case 'offline':
        return 'bg-gray-400';
      default:
        return 'bg-green-400';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'online':
        return 'Online';
      case 'away':
        return 'Ausente';
      case 'busy':
        return 'Ocupado';
      case 'offline':
        return 'Offline';
      default:
        return 'Online';
    }
  };

  return (
    <div className="bg-gray-900/95 backdrop-blur-xl border-b border-gray-800 p-4">
      <div className="flex items-center justify-between">
        {/* Left Side - Title and Status */}
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-3">
            <div className="relative">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-cyan-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/25">
                <Brain className="h-6 w-6 text-white" />
              </div>
              <div className={`absolute -bottom-1 -right-1 w-4 h-4 ${getStatusColor(status)} rounded-full border-2 border-gray-900 animate-pulse`}></div>
            </div>
            <div>
              <h1 className="text-white font-bold text-lg">{title}</h1>
              {subtitle && (
                <p className="text-gray-400 text-sm">{subtitle}</p>
              )}
            </div>
          </div>
          
          {/* Status Indicator */}
          <div className="flex items-center space-x-2">
            <div className={`w-2 h-2 ${getStatusColor(status)} rounded-full animate-pulse`}></div>
            <span className="text-xs text-gray-400">{getStatusText(status)}</span>
          </div>
        </div>

        {/* Right Side - Actions */}
        <div className="flex items-center space-x-2">
          {/* System Status */}
          <div className="flex items-center space-x-1 mr-4">
            <div className="flex items-center space-x-1 text-xs text-gray-400">
              <Wifi className="h-3 w-3" />
              <span>WiFi</span>
            </div>
            <div className="flex items-center space-x-1 text-xs text-gray-400">
              <Battery className="h-3 w-3" />
              <span>85%</span>
            </div>
            <div className="flex items-center space-x-1 text-xs text-gray-400">
              <SignalHigh className="h-3 w-3" />
              <span>4G</span>
            </div>
          </div>

          {/* Action Buttons */}
          <button
            onClick={onSearchClick}
            className="p-2 text-gray-400 hover:text-white hover:bg-gray-800/50 rounded-lg transition-all duration-200"
          >
            <Search className="h-4 w-4" />
          </button>
          
          <button
            onClick={onFilterClick}
            className="p-2 text-gray-400 hover:text-white hover:bg-gray-800/50 rounded-lg transition-all duration-200"
          >
            <Filter className="h-4 w-4" />
          </button>
          
          <button
            onClick={onSettingsClick}
            className="p-2 text-gray-400 hover:text-white hover:bg-gray-800/50 rounded-lg transition-all duration-200"
          >
            <Settings className="h-4 w-4" />
          </button>
          
          <button
            onClick={onMoreClick}
            className="p-2 text-gray-400 hover:text-white hover:bg-gray-800/50 rounded-lg transition-all duration-200"
          >
            <MoreVertical className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatHeader; 