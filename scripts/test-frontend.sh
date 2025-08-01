#!/bin/bash

echo "🧪 TESTANDO FRONT-END IA-MARKDOWN"
echo "=================================="

# Verificar se o Node.js está instalado
if ! command -v node &> /dev/null; then
    echo "❌ Node.js não encontrado. Instale o Node.js primeiro."
    exit 1
fi

# Verificar se o npm está instalado
if ! command -v npm &> /dev/null; then
    echo "❌ npm não encontrado. Instale o npm primeiro."
    exit 1
fi

# Navegar para o frontend
cd frontend

# Verificar se as dependências estão instaladas
if [ ! -d "node_modules" ]; then
    echo "📦 Instalando dependências..."
    npm install
fi

# Verificar se o backend está rodando
echo "🔍 Verificando conexão com o backend..."
if curl -s http://localhost:8000/health/ > /dev/null; then
    echo "✅ Backend está rodando em http://localhost:8000"
else
    echo "⚠️  Backend não está rodando em http://localhost:8000"
    echo "   Certifique-se de que o backend está iniciado antes de continuar."
fi

# Iniciar o servidor de desenvolvimento
echo "🌐 Iniciando servidor de desenvolvimento..."
echo "   Frontend: http://localhost:3000"
echo "   API: http://localhost:8000"
echo ""
echo "📋 Para testar:"
echo "   1. Acesse http://localhost:3000"
echo "   2. Clique em 'Entrar com Keycloak'"
echo "   3. Faça login com admin / admin123"
echo "   4. Teste o chat com IA"
echo ""
echo "Pressione Ctrl+C para parar o servidor"

npm run dev 