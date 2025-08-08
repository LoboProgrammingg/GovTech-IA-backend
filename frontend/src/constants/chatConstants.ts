export interface ProcessingStep {
  id: string;
  text: string;
  icon: React.ReactNode;
  completed: boolean;
  progress?: number;
}

export const PROCESSING_STEPS: ProcessingStep[] = [
  {
    id: 'thinking',
    text: 'Analisando pergunta...',
    icon: '🧠',
    completed: false,
  },
  {
    id: 'web-search',
    text: 'Buscando informações na web...',
    icon: '🌐',
    completed: false,
  },
  {
    id: 'reflection',
    text: 'Processando reflexão...',
    icon: '🧠',
    completed: false,
  },
  {
    id: 'generating',
    text: 'Gerando resposta...',
    icon: '📝',
    completed: false,
  },
];
