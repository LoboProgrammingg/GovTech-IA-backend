import React from 'react';
import Layout from '@/components/Layout/Layout';
import Card from '@/components/ui/Card';

const ExamplePage: React.FC = () => {
  return (
    <Layout
      title="Dashboard"
      subtitle="Visão Geral do Sistema"
      showHeader={true}
    >
      <div className="p-6 space-y-6">
        {/* Welcome Section */}
        <div className="bg-gradient-to-r from-blue-900/30 to-cyan-900/30 border border-blue-500/40 rounded-xl p-6 shadow-2xl hover:shadow-blue-500/30 transition-all duration-300 backdrop-blur-sm">
          <h2 className="text-2xl font-bold text-white mb-2">
            Bem-vindo ao GovTech IA
          </h2>
          <p className="text-gray-300">
            Este é um exemplo de como usar o novo Layout moderno e padronizado.
          </p>
        </div>

        {/* Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <Card className="bg-gray-800/50 border border-gray-700 hover:border-gray-600 transition-all duration-300">
            <div className="p-6">
              <h3 className="text-lg font-semibold text-white mb-2">
                Estatísticas
              </h3>
              <p className="text-gray-400 text-sm">
                Visualize métricas e dados importantes do sistema.
              </p>
            </div>
          </Card>

          <Card className="bg-gray-800/50 border border-gray-700 hover:border-gray-600 transition-all duration-300">
            <div className="p-6">
              <h3 className="text-lg font-semibold text-white mb-2">
                Configurações
              </h3>
              <p className="text-gray-400 text-sm">
                Gerencie as configurações do sistema e preferências.
              </p>
            </div>
          </Card>

          <Card className="bg-gray-800/50 border border-gray-700 hover:border-gray-600 transition-all duration-300">
            <div className="p-6">
              <h3 className="text-lg font-semibold text-white mb-2">
                Relatórios
              </h3>
              <p className="text-gray-400 text-sm">
                Acesse relatórios detalhados e análises.
              </p>
            </div>
          </Card>
        </div>

        {/* Content Section */}
        <div className="bg-gray-800/30 rounded-xl p-6 border border-gray-700">
          <h3 className="text-xl font-bold text-white mb-4">
            Características do Novo Layout
          </h3>
          <div className="space-y-3">
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-gray-300">
                Design moderno com gradientes e animações
              </span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-gray-300">
                Header responsivo com ações e perfil do usuário
              </span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-gray-300">Menu mobile otimizado</span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-gray-300">
                Background animado com partículas
              </span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-gray-300">
                TypeScript com tipagem completa
              </span>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default ExamplePage;
