import React from 'react';
import { Check, Loader2, Brain } from 'lucide-react';

interface ProcessingStep {
  id: string;
  text: string;
  icon: React.ReactNode;
  completed: boolean;
  progress?: number;
}

interface ProcessingAnimationProps {
  steps: ProcessingStep[];
}

const ProcessingAnimation: React.FC<ProcessingAnimationProps> = ({ steps }) => (
  <div className="flex justify-center mb-6">
    <div className="bg-gray-800 rounded-lg p-6 max-w-md w-full">
      <div className="flex items-center mb-4">
        <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center mr-3">
          <Brain className="w-4 h-4 text-white" />
        </div>
        <h3 className="text-lg font-semibold text-white">Processando...</h3>
      </div>
      
      <div className="space-y-4">
        {steps.map((step) => (
          <div key={step.id} className="flex items-center">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center mr-3 ${
              step.completed ? 'bg-green-500' : 'bg-gray-600'
            }`}>
              {step.completed ? (
                <Check className="w-4 h-4 text-white" />
              ) : (
                <Loader2 className="w-4 h-4 text-gray-400 animate-spin" />
              )}
            </div>
            <span className={`text-sm ${step.completed ? 'text-green-400' : 'text-gray-300'}`}>
              {step.text}
            </span>
          </div>
        ))}
      </div>
    </div>
  </div>
);

export default ProcessingAnimation;
