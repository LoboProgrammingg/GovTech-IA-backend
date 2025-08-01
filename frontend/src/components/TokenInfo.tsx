import React from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { Clock, Shield, User, Database, HardDrive } from 'lucide-react';

const TokenInfo: React.FC = () => {
  const { tokenInfo } = useAuth();

  const formatDate = (date: Date | undefined) => {
    if (!date) return 'N/A';
    return date.toLocaleString('pt-BR');
  };

  const getTimeUntilExpiry = (date: Date | undefined) => {
    if (!date) return 'N/A';
    const now = new Date();
    const diff = date.getTime() - now.getTime();
    const minutes = Math.floor(diff / (1000 * 60));
    const seconds = Math.floor((diff % (1000 * 60)) / 1000);
    
    if (diff < 0) return 'Expirado';
    if (minutes > 0) return `${minutes}m ${seconds}s`;
    return `${seconds}s`;
  };

  return (
    <div className="bg-gray-800 rounded-lg p-4 space-y-4">
      <h3 className="text-lg font-semibold text-white flex items-center space-x-2">
        <Shield className="h-5 w-5 text-blue-400" />
        <span>Informações dos Tokens</span>
      </h3>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* LocalStorage */}
        <div className="bg-gray-700 rounded-lg p-3">
          <div className="flex items-center space-x-2 mb-2">
            <HardDrive className="h-4 w-4 text-green-400" />
            <span className="text-sm font-medium text-gray-300">LocalStorage</span>
            <span className={`px-2 py-1 rounded-full text-xs ${
              tokenInfo.hasLocalToken 
                ? 'bg-green-500/20 text-green-400' 
                : 'bg-gray-500/20 text-gray-400'
            }`}>
              {tokenInfo.hasLocalToken ? 'Ativo' : 'Inativo'}
            </span>
          </div>
          
          {tokenInfo.hasLocalToken && tokenInfo.localTokenExpiry && (
            <div className="space-y-1 text-xs text-gray-400">
              <div className="flex items-center space-x-1">
                <Clock className="h-3 w-3" />
                <span>Expira em: {formatDate(tokenInfo.localTokenExpiry)}</span>
              </div>
              <div className="text-blue-400">
                Tempo restante: {getTimeUntilExpiry(tokenInfo.localTokenExpiry)}
              </div>
            </div>
          )}
        </div>

        {/* SessionStorage */}
        <div className="bg-gray-700 rounded-lg p-3">
          <div className="flex items-center space-x-2 mb-2">
            <Database className="h-4 w-4 text-purple-400" />
            <span className="text-sm font-medium text-gray-300">SessionStorage</span>
            <span className={`px-2 py-1 rounded-full text-xs ${
              tokenInfo.hasSessionToken 
                ? 'bg-purple-500/20 text-purple-400' 
                : 'bg-gray-500/20 text-gray-400'
            }`}>
              {tokenInfo.hasSessionToken ? 'Ativo' : 'Inativo'}
            </span>
          </div>
          
          {tokenInfo.hasSessionToken && tokenInfo.sessionTokenExpiry && (
            <div className="space-y-1 text-xs text-gray-400">
              <div className="flex items-center space-x-1">
                <Clock className="h-3 w-3" />
                <span>Expira em: {formatDate(tokenInfo.sessionTokenExpiry)}</span>
              </div>
              <div className="text-purple-400">
                Tempo restante: {getTimeUntilExpiry(tokenInfo.sessionTokenExpiry)}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Resumo */}
      <div className="bg-gray-700 rounded-lg p-3">
        <div className="flex items-center space-x-2 mb-2">
          <User className="h-4 w-4 text-blue-400" />
          <span className="text-sm font-medium text-gray-300">Status Geral</span>
        </div>
        
        <div className="space-y-1 text-xs text-gray-400">
          <div className="flex justify-between">
            <span>Tokens válidos:</span>
            <span className="text-green-400">
              {(tokenInfo.hasLocalToken ? 1 : 0) + (tokenInfo.hasSessionToken ? 1 : 0)}
            </span>
          </div>
          <div className="flex justify-between">
            <span>LocalStorage:</span>
            <span className={tokenInfo.hasLocalToken ? 'text-green-400' : 'text-red-400'}>
              {tokenInfo.hasLocalToken ? '✓' : '✗'}
            </span>
          </div>
          <div className="flex justify-between">
            <span>SessionStorage:</span>
            <span className={tokenInfo.hasSessionToken ? 'text-green-400' : 'text-red-400'}>
              {tokenInfo.hasSessionToken ? '✓' : '✗'}
            </span>
          </div>
        </div>
      </div>

      {/* Informações técnicas */}
      <div className="bg-gray-700 rounded-lg p-3">
        <h4 className="text-sm font-medium text-gray-300 mb-2">Informações Técnicas</h4>
        <div className="space-y-1 text-xs text-gray-400">
          <div className="flex justify-between">
            <span>Chave LocalStorage:</span>
            <span className="text-blue-400">uggov_token_data</span>
          </div>
          <div className="flex justify-between">
            <span>Chave SessionStorage:</span>
            <span className="text-purple-400">uggov_session_token</span>
          </div>
          <div className="flex justify-between">
            <span>Expiração automática:</span>
            <span className="text-green-400">60 segundos</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TokenInfo; 