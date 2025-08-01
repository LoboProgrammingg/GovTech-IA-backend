import React from 'react';

interface LogoProps {
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showText?: boolean;
  className?: string;
}

const Logo: React.FC<LogoProps> = ({ 
  size = 'md', 
  showText = true, 
  className = '' 
}) => {
  const sizeClasses = {
    sm: 'h-8 w-8',
    md: 'h-12 w-12',
    lg: 'h-16 w-16',
    xl: 'h-20 w-20'
  };

  const textSizes = {
    sm: 'text-sm',
    md: 'text-base',
    lg: 'text-lg',
    xl: 'text-xl'
  };

  return (
    <div className={`flex items-center space-x-3 ${className}`}>
      {/* Logo Image - Sem fundo azul */}
      <div className={`${sizeClasses[size]} flex items-center justify-center relative`}>
        {/* Logo real do MTI */}
        <img 
          src="/images/mti.png" 
          alt="Logo MTI" 
          className="w-full h-full object-contain"
        />
        
        {/* Indicador de status online */}
        <div className="absolute -top-1 -right-1 h-3 w-3 bg-green-500 rounded-full border-2 border-white animate-pulse"></div>
      </div>
      
      {/* Texto da logo */}
      {showText && (
        <div className="flex flex-col">
          <h1 className={`font-bold text-gray-900 ${textSizes[size]} flex items-center`}>
            GovTech IA
            <span className="ml-2 text-yellow-500">✨</span>
          </h1>
          <p className={`text-gray-600 ${size === 'sm' ? 'text-xs' : 'text-sm'}`}>
            Empresa Mato-grossense de Tecnologia da Informação
          </p>
        </div>
      )}
    </div>
  );
};

export default Logo; 