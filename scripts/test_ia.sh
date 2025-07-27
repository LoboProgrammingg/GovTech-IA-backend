#!/bin/bash

# Script para testar a IA sem Keycloak
# Uso: ./scripts/test_ia.sh

echo "🧪 TESTE DA IA - SEM KEYCLOAK"
echo "=============================="

# Verificar se o servidor está rodando
echo "1. Verificando se o servidor está rodando..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Servidor está rodando"
else
    echo "❌ Servidor não está rodando"
    echo "Execute: poetry run python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload"
    exit 1
fi

echo ""
echo "2. Verificando vectorstores FAISS..."
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import list_available_vectorstores
stores = list_available_vectorstores()
print('Vectorstores disponíveis:', stores)
print('Total de vectorstores:', len(stores))
"

echo ""
echo "3. Testando busca básica..."
curl -X POST http://localhost:8000/chat/test \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Quem é o responsável pela UGGOV?", "session_id": "test-basic"}' \
  | jq -r '.resposta' | head -10

echo ""
echo "4. Testando busca detalhada..."
curl -X POST http://localhost:8000/chat/test \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Me dê todas as informações sobre a UGGOV: responsável, funções, riscos, indicadores, iniciativas estratégicas, oportunidades de melhoria e ações do PTA", "session_id": "test-detailed"}' \
  | jq -r '.resposta' > teste_detalhado_uggov.md

echo "✅ Resposta detalhada salva em: teste_detalhado_uggov.md"

echo ""
echo "5. Verificando configuração dos retrievers..."
if [ -f "retriever_configs.json" ]; then
    echo "✅ Arquivo de configuração encontrado"
    echo "Configurações:"
    cat retriever_configs.json | jq '.sections | keys'
else
    echo "❌ Arquivo retriever_configs.json não encontrado"
fi

echo ""
echo "6. Verificando conexão com FAISS..."
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import load_vectorstore, get_vectorstore_path_by_name
try:
    vs = load_vectorstore(get_vectorstore_path_by_name('colaborador_unidade'))
    if vs:
        print('✅ Conexão com FAISS funcionando')
        docs = vs.similarity_search('UGGOV', k=1)
        print(f'✅ Busca funcionando - {len(docs)} documentos encontrados')
    else:
        print('❌ Falha ao carregar vectorstore')
except Exception as e:
    print(f'❌ Erro na conexão: {e}')
"

echo ""
echo "🎯 PRÓXIMOS PASSOS:"
echo "1. Abra http://localhost:8000/docs no navegador"
echo "2. Teste o endpoint POST /chat/test"
echo "3. Compare as respostas com o esperado"
echo "4. Se necessário, reexecute a ingestão de documentos" 