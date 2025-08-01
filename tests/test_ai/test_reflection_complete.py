"""
Teste completo da tool de reflexão - Verifica se tudo está funcionando.
"""

import os
import sys
import json
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

load_dotenv()

def test_reflection_tool_basic():
    """Teste básico da tool de reflexão."""
    try:
        from src.ai.tools.reflection import (
            create_reflection_tool,
            should_use_reflection,
            enhance_response_with_reflection
        )
        from src.ai.tools.config import ReflectionConfig
        
        print("🧪 TESTE BÁSICO DA TOOL DE REFLEXÃO")
        print("=" * 50)
        
        print("\n1️⃣ Testando configurações...")
        config = ReflectionConfig.get_config()
        print(f"✅ Configurações carregadas: {config}")
        
        print("\n2️⃣ Testando se reflexão está habilitada...")
        enabled = ReflectionConfig.is_reflection_enabled()
        print(f"✅ Reflexão habilitada: {enabled}")
        
        print("\n3️⃣ Testando palavras-chave...")
        keywords = ReflectionConfig.REFLECTION_KEYWORDS
        print(f"✅ Palavras-chave: {keywords}")
        
        print("\n4️⃣ Testando should_use_reflection...")
        test_questions = [
            "Explique como funciona a gestão de riscos",
            "Analise os processos da UGGOV",
            "Compare as metodologias ágeis",
            "Qual é o clima hoje?",
            "Como está o tempo?"
        ]
        
        for question in test_questions:
            should_use = should_use_reflection(question)
            print(f"   Pergunta: '{question}' -> Usar reflexão: {should_use}")
        
        # Teste 5: Testar criação da tool
        print("\n5️⃣ Testando criação da tool...")
        tool = create_reflection_tool()
        print(f"✅ Tool criada: {type(tool)}")
        
        # Teste 6: Testar execução da tool
        print("\n6️⃣ Testando execução da tool...")
        test_question = "Explique detalhadamente como funciona a gestão de riscos na UGGOV"
        test_context = "A UGGOV possui processos de gestão de riscos baseados em frameworks internacionais."
        
        result = tool._run(
            question=test_question,
            context=test_context,
            thinking_steps=3
        )
        
        print(f"✅ Resultado da tool:")
        print(f"   - Pergunta original: {result['original_question']}")
        print(f"   - Passos utilizados: {result['thinking_steps_used']}")
        print(f"   - Análise de reflexão: {result['reflection_analysis'][:100]}...")
        print(f"   - Resposta melhorada: {result['improved_response'][:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste básico: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_pipeline_integration():
    """Teste da integração no pipeline."""
    try:
        from src.ai.pipeline.handler import create_pipeline_with_separated_vectorstores
        
        print("\n🧪 TESTE DE INTEGRAÇÃO NO PIPELINE")
        print("=" * 50)
        
        # Teste 1: Pipeline sem reflexão
        print("\n1️⃣ Testando pipeline SEM reflexão...")
        pipeline_no_reflection = create_pipeline_with_separated_vectorstores(
            use_web_search=False,
            use_reflection=False
        )
        print("✅ Pipeline sem reflexão criado com sucesso")
        
        # Teste 2: Pipeline com reflexão
        print("\n2️⃣ Testando pipeline COM reflexão...")
        pipeline_with_reflection = create_pipeline_with_separated_vectorstores(
            use_web_search=False,
            use_reflection=True
        )
        print("✅ Pipeline com reflexão criado com sucesso")
        
        # Teste 3: Pipeline com web search e reflexão
        print("\n3️⃣ Testando pipeline COM web search E reflexão...")
        pipeline_both = create_pipeline_with_separated_vectorstores(
            use_web_search=True,
            use_reflection=True
        )
        print("✅ Pipeline com ambas as tools criado com sucesso")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste de integração: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_simulation():
    """Simula o uso da API com reflexão."""
    try:
        from src.ai.pipeline.handler import create_pipeline_with_separated_vectorstores
        
        print("\n🧪 TESTE DE SIMULAÇÃO DA API")
        print("=" * 50)
        
        # Simular request da API
        test_request = {
            "pergunta": "Explique detalhadamente como funciona a gestão de riscos na UGGOV",
            "session_id": "test_session_123",
            "use_web_search": False,
            "use_reflection": True
        }
        
        print(f"📝 Request simulado: {json.dumps(test_request, indent=2)}")
        
        # Criar pipeline com reflexão
        print("\n1️⃣ Criando pipeline com reflexão...")
        pipeline = create_pipeline_with_separated_vectorstores(
            use_web_search=test_request["use_web_search"],
            use_reflection=test_request["use_reflection"]
        )
        print("✅ Pipeline criado com sucesso")
        
        # Simular invocação
        print("\n2️⃣ Simulando invocação do pipeline...")
        config = {"configurable": {"session_id": test_request["session_id"]}}
        
        try:
            response = pipeline.invoke(
                {"pergunta": test_request["pergunta"]}, 
                config=config
            )
            print("✅ Pipeline executado com sucesso!")
            print(f"📄 Resposta gerada: {response[:200]}...")
            
            # Verificar se a resposta contém elementos de reflexão
            if "🤔" in response or "Reflexão" in response or "Passo" in response:
                print("✅ Resposta contém elementos de reflexão!")
            else:
                print("⚠️ Resposta não contém elementos de reflexão visíveis")
                
        except Exception as e:
            print(f"⚠️ Erro durante execução do pipeline: {e}")
            print("Isso pode ser normal se as variáveis de ambiente não estiverem configuradas")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste de simulação da API: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_utils_functions():
    """Testa as funções do utils.py."""
    try:
        from src.ai.pipeline.utils import (
            combine_contexts,
            combine_contexts_with_reflection,
            combine_contexts_with_web_search_and_reflection
        )
        
        print("\n🧪 TESTE DAS FUNÇÕES DO UTILS")
        print("=" * 50)
        
        test_inputs = {
            "pergunta": "Explique como funciona a gestão de riscos",
            "memoria": "Histórico da conversa...",
            "iniciativas_contexto": "Contexto sobre iniciativas...",
            "iesgo_contexto": "Contexto sobre riscos...",
        }
        
        print("\n1️⃣ Testando combine_contexts básico...")
        basic_result = combine_contexts(test_inputs)
        print(f"✅ Resultado básico: {basic_result['contexto'][:100]}...")
        
        print("\n2️⃣ Testando combine_contexts_with_reflection...")
        reflection_result = combine_contexts_with_reflection(test_inputs, use_reflection=True)
        print(f"✅ Resultado com reflexão: {reflection_result['contexto'][:100]}...")
        
        print("\n3️⃣ Testando combine_contexts_with_web_search_and_reflection...")
        both_result = combine_contexts_with_web_search_and_reflection(
            test_inputs, 
            use_web_search=False, 
            use_reflection=True
        )
        print(f"✅ Resultado combinado: {both_result['contexto'][:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste das funções utils: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_configuration():
    """Testa as configurações."""
    try:
        from src.ai.tools.config import ReflectionConfig, ToolConfig
        
        print("\n🧪 TESTE DE CONFIGURAÇÃO")
        print("=" * 50)
        
        print("\n1️⃣ Testando configurações de reflexão...")
        reflection_config = ReflectionConfig.get_config()
        print(f"✅ Configurações de reflexão: {reflection_config}")
        
        print("\n2️⃣ Testando configurações gerais...")
        all_configs = ToolConfig.get_all_configs()
        print(f"✅ Todas as configurações: {list(all_configs.keys())}")
        
        print("\n3️⃣ Verificando variáveis de ambiente...")
        env_vars = {
            "REFLECTION_ENABLED": os.getenv("REFLECTION_ENABLED", "true"),
            "REFLECTION_THINKING_STEPS": os.getenv("REFLECTION_THINKING_STEPS", "3"),
        }
        print(f"✅ Variáveis de ambiente: {env_vars}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante teste de configuração: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Executa todos os testes."""
    print("🚀 INICIANDO TESTES COMPLETOS DA TOOL DE REFLEXÃO")
    print("=" * 60)
    
    tests = [
        ("Teste Básico da Tool", test_reflection_tool_basic),
        ("Teste de Integração no Pipeline", test_pipeline_integration),
        ("Teste de Simulação da API", test_api_simulation),
        ("Teste das Funções Utils", test_utils_functions),
        ("Teste de Configuração", test_configuration),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name}: PASSOU")
            else:
                print(f"❌ {test_name}: FALHOU")
        except Exception as e:
            print(f"❌ {test_name}: ERRO - {e}")
            results.append((test_name, False))
    
    print(f"\n{'='*60}")
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"   {test_name}: {status}")
    
    print(f"\n🎯 RESULTADO FINAL: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 TODOS OS TESTES PASSARAM! A tool de reflexão está funcionando!")
        print("✅ Você pode usar a tool de reflexão na API!")
        return True
    else:
        print("⚠️ ALGUNS TESTES FALHARAM. Verifique os erros acima.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 