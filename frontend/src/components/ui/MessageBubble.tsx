import React, { useState, useRef, useEffect, useCallback, useMemo } from 'react';
import { User, Copy, Check, Download, ThumbsUp, ThumbsDown, MessageSquare, Bot, ExternalLink, FileText } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { ChatMessage } from '../../lib/chatStorage';

interface MessageBubbleProps {
  message: ChatMessage;
  isDarkMode?: boolean;
}

// Enhanced markdown components for better performance and design
const createMarkdownComponents = (isDarkMode: boolean) => ({
  // Enhanced Headings
  h1: ({ children }: { children: React.ReactNode }) => (
    <h1 className={`text-3xl font-bold mt-8 mb-6 border-b-2 pb-4 transition-all duration-300 ${
      isDarkMode
        ? 'text-blue-200 border-blue-700/50'
        : 'text-blue-800 border-blue-300/50'
    }`}>
      {children}
    </h1>
  ),
  h2: ({ children }: { children: React.ReactNode }) => (
    <h2 className={`text-2xl font-bold mt-6 mb-4 border-b-2 pb-3 transition-all duration-300 ${
      isDarkMode
        ? 'text-blue-300 border-blue-700/50'
        : 'text-blue-700 border-blue-300/50'
    }`}>
      {children}
    </h2>
  ),
  h3: ({ children }: { children: React.ReactNode }) => (
    <h3 className={`text-xl font-semibold mt-5 mb-3 transition-all duration-300 ${
      isDarkMode ? 'text-blue-400' : 'text-blue-600'
    }`}>
      {children}
    </h3>
  ),
  h4: ({ children }: { children: React.ReactNode }) => (
    <h4 className={`text-lg font-semibold mt-4 mb-2 transition-all duration-300 ${
      isDarkMode ? 'text-blue-400' : 'text-blue-600'
    }`}>
      {children}
    </h4>
  ),
  h5: ({ children }: { children: React.ReactNode }) => (
    <h5 className={`text-base font-semibold mt-3 mb-2 transition-all duration-300 ${
      isDarkMode ? 'text-blue-400' : 'text-blue-600'
    }`}>
      {children}
    </h5>
  ),
  h6: ({ children }: { children: React.ReactNode }) => (
    <h6 className={`text-sm font-semibold mt-2 mb-1 transition-all duration-300 ${
      isDarkMode ? 'text-blue-400' : 'text-blue-600'
    }`}>
      {children}
    </h6>
  ),

  // Enhanced Paragraphs
  p: ({ children }: { children: React.ReactNode }) => (
    <p className={`mb-4 leading-relaxed text-base transition-all duration-300 ${
      isDarkMode ? 'text-slate-200' : 'text-slate-700'
    }`}>
      {children}
    </p>
  ),

  // Enhanced Lists
  ul: ({ children }: { children: React.ReactNode }) => (
    <ul className={`list-disc list-inside mb-6 space-y-2 ml-4 transition-all duration-300 ${
      isDarkMode ? 'text-slate-200' : 'text-slate-700'
    }`}>
      {children}
    </ul>
  ),
  ol: ({ children }: { children: React.ReactNode }) => (
    <ol className={`list-decimal list-inside mb-6 space-y-2 ml-4 transition-all duration-300 ${
      isDarkMode ? 'text-slate-200' : 'text-slate-700'
    }`}>
      {children}
    </ol>
  ),
  li: ({ children }: { children: React.ReactNode }) => (
    <li className={`mb-2 transition-all duration-300 ${
      isDarkMode ? 'text-slate-200' : 'text-slate-700'
    }`}>
      {children}
    </li>
  ),

  // Enhanced Links
  a: ({ href, children }: { href?: string; children: React.ReactNode }) => (
    <a 
      href={href} 
      className="inline-flex items-center space-x-1 text-blue-400 hover:text-blue-300 underline hover:no-underline transition-all duration-300 hover:shadow-lg group"
      target="_blank" 
      rel="noopener noreferrer"
      aria-label={`Abrir link externo: ${children}`}
    >
      <span>{children}</span>
      <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
    </a>
  ),

  // Enhanced Code
  code: ({ className, children }: { className?: string; children: React.ReactNode }) => {
    const match = /language-(\w+)/.exec(className || '');
    return match ? (
      <pre className={`p-6 rounded-xl overflow-x-auto my-6 border shadow-lg transition-all duration-300 ${
        isDarkMode
          ? 'bg-slate-800/80 border-slate-600/50'
          : 'bg-slate-100/80 border-slate-300/50'
      }`}>
        <code className="text-slate-200 font-mono text-sm leading-relaxed">{children}</code>
      </pre>
    ) : (
      <code className={`px-3 py-1 rounded-lg text-sm font-mono transition-all duration-300 ${
        isDarkMode
          ? 'bg-slate-700/80 text-slate-200'
          : 'bg-slate-200/80 text-slate-800'
      }`}>
        {children}
      </code>
    );
  },

  // Enhanced Tables
  table: ({ children }: { children: React.ReactNode }) => (
    <div className={`overflow-x-auto my-6 rounded-xl border shadow-lg transition-all duration-300 ${
      isDarkMode
        ? 'border-slate-600/50'
        : 'border-slate-300/50'
    }`}>
      <table className="min-w-full">
        {children}
      </table>
    </div>
  ),
  thead: ({ children }: { children: React.ReactNode }) => (
    <thead className={isDarkMode ? 'bg-slate-700/80' : 'bg-slate-100/80'}>
      {children}
    </thead>
  ),
  tbody: ({ children }: { children: React.ReactNode }) => (
    <tbody className={isDarkMode ? 'bg-slate-800/80' : 'bg-white/80'}>
      {children}
    </tbody>
  ),
  tr: ({ children }: { children: React.ReactNode }) => (
    <tr className={`border-b transition-all duration-300 ${
      isDarkMode
        ? 'border-slate-600/50 hover:bg-slate-700/60'
        : 'border-slate-300/50 hover:bg-slate-50/60'
    }`}>
      {children}
    </tr>
  ),
  th: ({ children }: { children: React.ReactNode }) => (
    <th className={`px-6 py-4 text-left font-semibold border-r transition-all duration-300 ${
      isDarkMode
        ? 'text-slate-200 border-slate-600/50'
        : 'text-slate-700 border-slate-300/50'
    }`}>
      {children}
    </th>
  ),
  td: ({ children }: { children: React.ReactNode }) => (
    <td className={`px-6 py-4 border-r transition-all duration-300 ${
      isDarkMode
        ? 'text-slate-200 border-slate-600/50'
        : 'text-slate-700 border-slate-300/50'
    }`}>
      {children}
    </td>
  ),

  // Enhanced Blockquotes
  blockquote: ({ children }: { children: React.ReactNode }) => (
    <blockquote className={`border-l-4 border-blue-500 pl-6 my-6 italic p-6 rounded-r-xl shadow-lg transition-all duration-300 ${
      isDarkMode
        ? 'text-slate-300 bg-slate-800/50'
        : 'text-slate-600 bg-slate-50/50'
    }`}>
      {children}
    </blockquote>
  ),

  // Enhanced Horizontal Rules
  hr: () => (
    <hr className={`my-8 border-t-2 transition-all duration-300 ${
      isDarkMode ? 'border-slate-600/50' : 'border-slate-300/50'
    }`} />
  ),

  // Enhanced Text Formatting
  strong: ({ children }: { children: React.ReactNode }) => (
    <strong className={`font-bold transition-all duration-300 ${
      isDarkMode ? 'text-slate-100' : 'text-slate-800'
    }`}>
      {children}
    </strong>
  ),
  em: ({ children }: { children: React.ReactNode }) => (
    <em className={`italic transition-all duration-300 ${
      isDarkMode ? 'text-slate-300' : 'text-slate-600'
    }`}>
      {children}
    </em>
  ),
  del: ({ children }: { children: React.ReactNode }) => (
    <del className={`line-through transition-all duration-300 ${
      isDarkMode ? 'text-slate-400' : 'text-slate-500'
    }`}>
      {children}
    </del>
  ),

  // Enhanced Images
  img: ({ src, alt }: { src?: string; alt?: string }) => (
    <img 
      src={src} 
      alt={alt} 
      className={`max-w-full h-auto rounded-xl my-6 mx-auto border shadow-lg transition-all duration-300 hover:scale-105 ${
        isDarkMode
          ? 'border-slate-600/50'
          : 'border-slate-300/50'
      }`}
      loading="lazy"
    />
  ),

  // Enhanced Pre
  pre: ({ children }: { children: React.ReactNode }) => (
    <pre className={`p-6 rounded-xl overflow-x-auto my-6 border shadow-lg transition-all duration-300 ${
      isDarkMode
        ? 'bg-slate-800/80 border-slate-600/50'
        : 'bg-slate-100/80 border-slate-300/50'
    }`}>
      {children}
    </pre>
  ),
});

const MessageBubble: React.FC<MessageBubbleProps> = ({ message, isDarkMode = true }) => {
  // State
  const [isCopied, setIsCopied] = useState(false);
  const [isLiked, setIsLiked] = useState(false);
  const [isDisliked, setIsDisliked] = useState(false);
  const [showActions, setShowActions] = useState(false);
  
  // Refs
  const messageRef = useRef<HTMLDivElement>(null);

  // Memoized values
  const markdownComponents = useMemo(() => createMarkdownComponents(isDarkMode), [isDarkMode]);
  
  // Process text to ensure proper markdown formatting
  const processedText = useMemo(() => {
    if (!message.text) return '';
    
    // Ensure proper spacing around markdown syntax
    let text = message.text
      // Fix bold formatting - ensure proper spacing
      .replace(/\*\*([^*]+)\*\*/g, '**$1**')
      // Fix italic formatting - ensure proper spacing
      .replace(/\*([^*]+)\*/g, '*$1*')
      // Fix code formatting
      .replace(/`([^`]+)`/g, '`$1`')
      // Fix link formatting
      .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '[$1]($2)')
      // Ensure proper line breaks for lists
      .replace(/\n\s*[-*+]\s+/g, '\n- ')
      .replace(/\n\s*\d+\.\s+/g, '\n1. ');
    
    return text;
  }, [message.text]);
  
  const formatTimestamp = useCallback((timestamp: Date) => {
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
      day: '2-digit',
      month: '2-digit',
      year: 'numeric'
    }).format(timestamp);
  }, []);

  // Handlers
  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(message.text);
      setIsCopied(true);
      setTimeout(() => setIsCopied(false), 2000);
    } catch (error) {
      console.error('Failed to copy text:', error);
    }
  }, [message.text]);

  const handleDownload = useCallback(() => {
    const blob = new Blob([message.text], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `message-${message.id}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [message.text, message.id]);

  const handleLike = useCallback(() => {
    setIsLiked(prev => !prev);
    if (isDisliked) setIsDisliked(false);
  }, [isDisliked]);

  const handleDislike = useCallback(() => {
    setIsDisliked(prev => !prev);
    if (isLiked) setIsLiked(false);
  }, [isLiked]);

  // Enhanced entrance animation
  useEffect(() => {
    if (messageRef.current) {
      messageRef.current.style.opacity = '0';
      messageRef.current.style.transform = 'translateY(30px) scale(0.95)';
      
      const timer = setTimeout(() => {
        if (messageRef.current) {
          messageRef.current.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
          messageRef.current.style.opacity = '1';
          messageRef.current.style.transform = 'translateY(0) scale(1)';
        }
      }, 100);
      
      return () => clearTimeout(timer);
    }
  }, [message.id]);

  return (
    <div 
      ref={messageRef}
      className={`group relative flex ${message.isUser ? 'justify-end' : 'justify-start'} mb-8 transition-all duration-300`}
      role="article"
      aria-label={`Mensagem ${message.isUser ? 'do usuário' : 'da IA'}`}
      onMouseEnter={() => setShowActions(true)}
      onMouseLeave={() => setShowActions(false)}
    >
      <div className={`max-w-[85%] ${message.isUser ? 'order-2' : 'order-1'} transition-all duration-300`}>
        <div className={`flex items-start space-x-4 ${message.isUser ? 'flex-row-reverse space-x-reverse' : 'flex-row'}`}>
          
          {/* Enhanced Avatar */}
          <div className={`flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center transition-all duration-300 overflow-hidden shadow-xl border-2 ${
            message.isUser 
              ? 'bg-gradient-to-br from-blue-500 via-purple-500 to-blue-600 shadow-blue-500/30 border-blue-400/60' 
              : isDarkMode
                ? 'bg-gradient-to-br from-slate-600 via-slate-700 to-slate-800 shadow-slate-500/30 border-slate-500/60'
                : 'bg-gradient-to-br from-slate-200 via-slate-300 to-slate-400 shadow-slate-400/30 border-slate-400/60'
          }`}>
            {message.isUser ? (
              <User className="w-6 h-6 text-white transition-transform duration-300" />
            ) : (
              <>
                {/* Robot Avatar for IA */}
                <img 
                  src="/images/up_body.png" 
                  alt="IA Robot Avatar" 
                  className="w-full h-full object-cover rounded-full transition-transform duration-300"
                  onError={(e) => {
                    const target = e.target as HTMLImageElement;
                    target.style.display = 'none';
                    const fallback = target.parentElement?.querySelector('.fallback-icon') as HTMLElement;
                    if (fallback) {
                      fallback.classList.remove('hidden');
                    }
                  }}
                />
                <div className="fallback-icon hidden absolute inset-0 bg-gradient-to-br from-slate-600 via-slate-700 to-slate-800 rounded-full flex items-center justify-center">
                  <Bot className="w-6 h-6 text-white" />
                </div>
              </>
            )}
          </div>

          {/* Enhanced Message Content */}
          <div className={`flex-1 ${message.isUser ? 'text-right' : 'text-left'}`}>
            
            {/* Enhanced Message Container */}
            <div className={`relative group/message inline-block max-w-full rounded-2xl p-6 transition-all duration-300 border-2 shadow-xl ${
              message.isUser
                ? 'bg-gradient-to-br from-blue-600 via-purple-600 to-blue-700 text-white shadow-blue-500/30 border-blue-400/40'
                : isDarkMode
                  ? 'bg-gradient-to-br from-slate-800 via-slate-900 to-slate-800 text-slate-100 shadow-slate-500/30 border-slate-600/40'
                  : 'bg-gradient-to-br from-white via-slate-50 to-white text-slate-800 shadow-slate-400/30 border-slate-300/40'
            }`}>
              
              {/* Enhanced Message Actions */}
              {!message.isUser && (
                <div className={`absolute -top-3 -right-3 opacity-0 group-hover/message:opacity-100 transition-all duration-300 ${
                  showActions ? 'opacity-100' : 'opacity-0'
                }`}>
                  <div className={`flex items-center space-x-1 rounded-xl p-2 shadow-xl border backdrop-blur-sm ${
                    isDarkMode
                      ? 'bg-slate-800/95 border-slate-600/60'
                      : 'bg-white/95 border-slate-300/60'
                  }`}>
                    
                    {/* Copy Button */}
                    <button
                      onClick={handleCopy}
                      className={`group/copy p-2 rounded-lg transition-all duration-300 hover:scale-110 ${
                        isDarkMode ? 'hover:bg-slate-700/80' : 'hover:bg-slate-100/80'
                      }`}
                      title="Copiar mensagem"
                      aria-label="Copiar mensagem"
                    >
                      {isCopied ? (
                        <Check className="w-4 h-4 text-emerald-400" />
                      ) : (
                        <Copy className={`w-4 h-4 transition-colors duration-300 group-hover/copy:text-blue-500 ${
                          isDarkMode ? 'text-slate-400' : 'text-slate-600'
                        }`} />
                      )}
                    </button>

                    {/* Download Button */}
                    <button
                      onClick={handleDownload}
                      className={`p-2 rounded-lg transition-all duration-300 hover:scale-110 ${
                        isDarkMode ? 'hover:bg-slate-700/80' : 'hover:bg-slate-100/80'
                      }`}
                      title="Baixar como Markdown"
                      aria-label="Baixar como Markdown"
                    >
                      <FileText className={`w-4 h-4 transition-colors duration-300 hover:text-blue-500 ${
                        isDarkMode ? 'text-slate-400' : 'text-slate-600'
                      }`} />
                    </button>

                    {/* Divider */}
                    <div className="w-px h-6 bg-slate-500/50"></div>

                    {/* Like Button */}
                    <button
                      onClick={handleLike}
                      className={`p-2 rounded-lg transition-all duration-300 hover:scale-110 ${
                        isDarkMode ? 'hover:bg-slate-700/80' : 'hover:bg-slate-100/80'
                      } ${isLiked ? 'text-emerald-400' : isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}
                      title="Gostar"
                      aria-label="Gostar da mensagem"
                    >
                      <ThumbsUp className="w-4 h-4" />
                    </button>

                    {/* Dislike Button */}
                    <button
                      onClick={handleDislike}
                      className={`p-2 rounded-lg transition-all duration-300 hover:scale-110 ${
                        isDarkMode ? 'hover:bg-slate-700/80' : 'hover:bg-slate-100/80'
                      } ${isDisliked ? 'text-red-400' : isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}
                      title="Não gostar"
                      aria-label="Não gostar da mensagem"
                    >
                      <ThumbsDown className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              )}

              {/* Enhanced Message Content */}
              <div className="prose prose-invert max-w-none">
                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                  components={markdownComponents}
                  remarkRehypeOptions={{
                    allowDangerousHtml: false,
                    passThrough: ['element']
                  }}
                >
                  {processedText}
                </ReactMarkdown>
              </div>
            </div>
            
            {/* Enhanced Timestamp */}
            <div className={`text-sm mt-3 transition-all duration-300 ${message.isUser ? 'text-right' : 'text-left'} ${
              isDarkMode ? 'text-slate-500' : 'text-slate-400'
            }`}>
              {formatTimestamp(message.timestamp)}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MessageBubble;
