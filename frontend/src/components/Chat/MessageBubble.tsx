import React from 'react';
import { ChatMessage } from '@/lib/chatStorage';
import { User, Bot } from 'lucide-react';

interface MessageBubbleProps {
  message: ChatMessage;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const formatTimestamp = (timestamp: Date) => {
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(timestamp);
  };

  const formatMarkdown = (text: string) => {
    const lines = text.split('\n');
    const formattedLines = lines.map((line, index) => {
      if (line.startsWith('### ')) {
        return <h3 key={index} className="text-lg font-semibold text-blue-400 mt-4 mb-2">{line.substring(4)}</h3>;
      }
      if (line.startsWith('## ')) {
        return <h2 key={index} className="text-xl font-bold text-blue-300 mt-6 mb-3">{line.substring(3)}</h2>;
      }
      if (line.startsWith('# ')) {
        return <h1 key={index} className="text-2xl font-bold text-blue-200 mt-8 mb-4">{line.substring(2)}</h1>;
      }
      if (line.startsWith('**') && line.endsWith('**')) {
        return <strong key={index} className="font-bold">{line.substring(2, line.length - 2)}</strong>;
      }
      if (line.startsWith('*') && line.endsWith('*')) {
        return <em key={index} className="italic">{line.substring(1, line.length - 1)}</em>;
      }
      if (line.startsWith('```')) {
        return <pre key={index} className="bg-gray-800 p-4 rounded-lg overflow-x-auto my-4"><code className="text-gray-200">{line.substring(3)}</code></pre>;
      }
      if (line.startsWith('`') && line.endsWith('`')) {
        return <code key={index} className="bg-gray-700 px-2 py-1 rounded text-sm">{line.substring(1, line.length - 1)}</code>;
      }
      if (line.startsWith('[') && line.includes('](') && line.endsWith(')')) {
        const match = line.match(/\[([^\]]+)\]\(([^)]+)\)/);
        if (match) {
          return <a key={index} href={match[2]} className="text-blue-400 hover:underline" target="_blank" rel="noopener noreferrer">{match[1]}</a>;
        }
      }
      if (line.startsWith('- ') || line.startsWith('* ')) {
        return <li key={index} className="ml-4 text-gray-300">{line.substring(2)}</li>;
      }
      if (line.startsWith('1. ')) {
        return <li key={index} className="ml-4 text-gray-300">{line.substring(3)}</li>;
      }
      if (line.trim() === '') {
        return <br key={index} />;
      }
      return <p key={index} className="mb-2 text-gray-200">{line}</p>;
    });

    return <div>{formattedLines}</div>;
  };

  return (
    <div className={`flex ${message.isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`max-w-3xl ${message.isUser ? 'order-2' : 'order-1'}`}>
        <div className={`flex items-start space-x-3 ${message.isUser ? 'flex-row-reverse space-x-reverse' : 'flex-row'}`}>
          {/* Avatar */}
          <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
            message.isUser 
              ? 'bg-blue-600' 
              : 'bg-gray-600'
          }`}>
            {message.isUser ? (
              <User className="w-4 h-4 text-white" />
            ) : (
              <Bot className="w-4 h-4 text-white" />
            )}
          </div>

          {/* Message Content */}
          <div className={`flex-1 ${message.isUser ? 'text-right' : 'text-left'}`}>
            <div className={`inline-block p-4 rounded-lg ${
              message.isUser
                ? 'bg-blue-600 text-white'
                : 'bg-gray-800 text-gray-100'
            }`}>
              <div className="prose prose-invert max-w-none">
                {formatMarkdown(message.text)}
              </div>
            </div>
            
            {/* Timestamp */}
            <div className={`text-xs text-gray-500 mt-1 ${message.isUser ? 'text-right' : 'text-left'}`}>
              {formatTimestamp(message.timestamp)}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MessageBubble;
