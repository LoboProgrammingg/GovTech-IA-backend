import React from 'react';

interface TechBackgroundProps {
  className?: string;
}

const TechBackground: React.FC<TechBackgroundProps> = ({ className = '' }) => {
  return (
    <div className={`absolute inset-0 z-0 ${className}`}>
      {/* Neural Network Grid */}
      <div className="absolute inset-0 opacity-5">
        <div className="absolute inset-0 tech-grid"></div>
      </div>
      
      {/* Data Flow Lines */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-1/4 left-0 w-full h-px bg-gradient-to-r from-transparent via-blue-400 to-transparent data-flow"></div>
        <div className="absolute top-1/2 left-0 w-full h-px bg-gradient-to-r from-transparent via-blue-300 to-transparent data-flow animation-delay-2000"></div>
        <div className="absolute top-3/4 left-0 w-full h-px bg-gradient-to-r from-transparent via-blue-500 to-transparent data-flow animation-delay-4000"></div>
      </div>
      
      {/* Floating Tech Particles */}
      <div className="absolute inset-0">
        <div className="absolute top-20 left-20 w-2 h-2 bg-blue-400 rounded-full animate-pulse tech-glow"></div>
        <div className="absolute top-40 right-32 w-1 h-1 bg-white rounded-full animate-pulse animation-delay-1000"></div>
        <div className="absolute bottom-32 left-40 w-1.5 h-1.5 bg-blue-300 rounded-full animate-pulse animation-delay-2000"></div>
        <div className="absolute bottom-20 right-20 w-1 h-1 bg-blue-500 rounded-full animate-pulse animation-delay-3000"></div>
        <div className="absolute top-1/3 left-1/4 w-1 h-1 bg-cyan-400 rounded-full animate-pulse animation-delay-1000"></div>
        <div className="absolute bottom-1/3 right-1/4 w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse animation-delay-3000"></div>
        <div className="absolute top-2/3 left-1/3 w-1 h-1 bg-indigo-400 rounded-full animate-pulse animation-delay-2000"></div>
      </div>
      
      {/* Circuit Lines */}
      <div className="absolute inset-0 opacity-10">
        <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
          <defs>
            <linearGradient id="circuitGradient" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.3" />
              <stop offset="50%" stopColor="#60a5fa" stopOpacity="0.6" />
              <stop offset="100%" stopColor="#3b82f6" stopOpacity="0.3" />
            </linearGradient>
          </defs>
          <path
            d="M10,20 Q30,10 50,20 T90,20 M10,40 Q30,30 50,40 T90,40 M10,60 Q30,50 50,60 T90,60 M10,80 Q30,70 50,80 T90,80"
            stroke="url(#circuitGradient)"
            strokeWidth="0.5"
            fill="none"
            className="circuit-pulse"
          />
        </svg>
      </div>
      
      {/* Hologram Effect */}
      <div className="absolute inset-0 opacity-5">
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-blue-400/20 via-transparent to-cyan-400/20 hologram-flicker"></div>
      </div>
      
      {/* Tech Grid Lines */}
      <div className="absolute inset-0 opacity-10">
        <div className="absolute top-0 left-1/4 w-px h-full bg-gradient-to-b from-transparent via-blue-400 to-transparent"></div>
        <div className="absolute top-0 left-1/2 w-px h-full bg-gradient-to-b from-transparent via-white to-transparent"></div>
        <div className="absolute top-0 left-3/4 w-px h-full bg-gradient-to-b from-transparent via-blue-300 to-transparent"></div>
        <div className="absolute top-1/4 left-0 w-full h-px bg-gradient-to-r from-transparent via-blue-400 to-transparent"></div>
        <div className="absolute top-1/2 left-0 w-full h-px bg-gradient-to-r from-transparent via-white to-transparent"></div>
        <div className="absolute top-3/4 left-0 w-full h-px bg-gradient-to-r from-transparent via-blue-300 to-transparent"></div>
      </div>
      
      {/* Matrix Rain Effect (Subtle) */}
      <div className="absolute inset-0 opacity-5">
        <div className="absolute top-0 left-10 w-px h-full bg-gradient-to-b from-transparent via-blue-400 to-transparent matrix-rain"></div>
        <div className="absolute top-0 left-20 w-px h-full bg-gradient-to-b from-transparent via-cyan-400 to-transparent matrix-rain animation-delay-2000"></div>
        <div className="absolute top-0 left-30 w-px h-full bg-gradient-to-b from-transparent via-blue-300 to-transparent matrix-rain animation-delay-4000"></div>
        <div className="absolute top-0 right-10 w-px h-full bg-gradient-to-b from-transparent via-blue-400 to-transparent matrix-rain animation-delay-1000"></div>
        <div className="absolute top-0 right-20 w-px h-full bg-gradient-to-b from-transparent via-cyan-400 to-transparent matrix-rain animation-delay-3000"></div>
        <div className="absolute top-0 right-30 w-px h-full bg-gradient-to-b from-transparent via-blue-300 to-transparent matrix-rain animation-delay-5000"></div>
      </div>
      
      {/* Neural Network Nodes */}
      <div className="absolute inset-0">
        <div className="absolute top-1/4 left-1/4 w-1 h-1 bg-blue-400 rounded-full animate-pulse tech-glow"></div>
        <div className="absolute top-1/3 right-1/3 w-1 h-1 bg-cyan-400 rounded-full animate-pulse animation-delay-1000"></div>
        <div className="absolute top-1/2 left-1/3 w-1 h-1 bg-emerald-400 rounded-full animate-pulse animation-delay-2000"></div>
        <div className="absolute top-2/3 right-1/4 w-1 h-1 bg-indigo-400 rounded-full animate-pulse animation-delay-3000"></div>
        <div className="absolute bottom-1/4 left-1/2 w-1 h-1 bg-blue-300 rounded-full animate-pulse animation-delay-1000"></div>
        <div className="absolute bottom-1/3 right-1/2 w-1 h-1 bg-cyan-300 rounded-full animate-pulse animation-delay-2000"></div>
      </div>
      
      {/* Energy Waves */}
      <div className="absolute inset-0 opacity-10">
        <div className="absolute top-0 left-0 w-full h-full">
          <div className="absolute inset-0 bg-gradient-to-r from-blue-400/10 via-transparent to-cyan-400/10 animate-pulse"></div>
          <div className="absolute inset-0 bg-gradient-to-b from-blue-400/5 via-transparent to-indigo-400/5 animate-pulse animation-delay-2000"></div>
        </div>
      </div>
    </div>
  );
};

export default TechBackground; 