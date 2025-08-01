import React from 'react';

interface TechLoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

const TechLoadingSpinner: React.FC<TechLoadingSpinnerProps> = ({ 
  size = 'md', 
  className = '' 
}) => {
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-8 h-8'
  };

  return (
    <div className={`relative ${sizeClasses[size]} ${className}`}>
      {/* Outer ring */}
      <div className="absolute inset-0 border-2 border-blue-400/30 rounded-full animate-spin"></div>
      
      {/* Inner ring */}
      <div className="absolute inset-1 border-2 border-blue-500 rounded-full animate-spin" style={{ animationDirection: 'reverse', animationDuration: '1.5s' }}></div>
      
      {/* Center dot */}
      <div className="absolute inset-2 bg-blue-400 rounded-full animate-pulse"></div>
      
      {/* Glow effect */}
      <div className="absolute inset-0 bg-blue-400/20 rounded-full animate-pulse"></div>
    </div>
  );
};

export default TechLoadingSpinner; 