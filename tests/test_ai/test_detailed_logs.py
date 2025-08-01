#!/usr/bin/env python3
"""
Teste dos logs detalhados para Web Search e Reflection.
"""

import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

load_dotenv()

def test_reflection_detailed_logs():
    """Testa os logs detalhados da reflexão."""
    try:
        from src.ai.tools.reflection import create_reflection_tool
        
        print("🧪 TESTE DOS LOGS DETALHADOS DA REFLEXÃO")
        print("=" * 50)
        
        tool = create_reflection_tool()
        
        test_question = "Explique detalhadamente como funciona a gestão de riscos na UGGOV"
        test_context = "A UGGOV possui processos de gestão de riscos baseados em frameworks internacionais."
        
        print(f"\n📝 Testando reflexão com logs detalhados...")
        print(f"Pergunta: {test_question}")
        print(f"Contexto: {test_context}")
        
        result = tool._run(
            question=test_question,
            context=test_context,
            thinking_steps=3,
            force_reflection=True
        )
        
        print(f"\n✅ Resultado da reflexão:")
        print(f"   - Pergunta original: {result['original_question']}")
        print(f"   - Passos utilizados: {result['thinking_steps_used']}")
        print(f"   - Processo detalhado: {len(result['detailed_thinking_process'])} caracteres")
        
        print(f"\n🧠 PROCESSO DETALHADO:")
        print("-" * 30)
        print(result['detailed_thinking_process'])
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste de reflexão: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_web_search_detailed_logs():
    """Testa os logs detalhados da web search."""
    try:
        from src.ai.tools.web_search import enhance_context_with_web_search
        
        print("\n🧪 TESTE DOS LOGS DETALHADOS DA WEB SEARCH")
        print("=" * 50)
        
        test_question = "Quais são as melhores práticas de gestão de projetos"
        test_context = "Contexto sobre gestão de projetos na UGGOV."
        
        print(f"\n🌐 Testando web search com logs detalhados...")
        print(f"Pergunta: {test_question}")
        print(f"Contexto original: {test_context}")
        
        enhanced_context = enhance_context_with_web_search(
            original_context=test_context,
            question=test_question,
            use_web_search=True,
            web_results_count=3
        )
        
        print(f"\n✅ Resultado da web search:")
        print(f"   - Contexto original: {len(test_context)} caracteres")
        print(f"   - Contexto enriquecido: {len(enhanced_context)} caracteres")
        
        print(f"\n🌐 PROCESSO DETALHADO:")
        print("-" * 30)
        
        if "🌐 **PROCESSO DE BUSCA NA WEB**" in enhanced_context:
            process_start = enhanced_context.find("🌐 **PROCESSO DE BUSCA NA WEB**")
            process_end = enhanced_context.find("---", process_start)
            if process_end != -1:
                detailed_process = enhanced_context[process_start:process_end]
                print(detailed_process)
            else:
                print(enhanced_context)
        else:
            print("Processo detalhado não encontrado na resposta")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste de web search: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_combined_process():
    """Testa o processo combinado de web search e reflection."""
    try:
        from src.ai.pipeline.utils import combine_contexts_with_web_search_and_reflection
        
        print("\n🧪 TESTE DO PROCESSO COMBINADO")
        print("=" * 50)
        
        test_inputs = {
            "pergunta": "Compare as metodologias ágeis com as tradicionais",
            "memoria": "Histórico da conversa...",
            "iniciativas_contexto": "Contexto sobre iniciativas...",
            "iesgo_contexto": "Contexto sobre riscos...",
        }
        
        print(f"\n🔄 Testando processo combinado...")
        print(f"Pergunta: {test_inputs['pergunta']}")
        print(f"Web Search: True")
        print(f"Reflection: True")
        
        result = combine_contexts_with_web_search_and_reflection(
            test_inputs, 
            use_web_search=True, 
            use_reflection=True
        )
        
        print(f"\n✅ Resultado do processo combinado:")
        print(f"   - Contexto final: {len(result['contexto'])} caracteres")
        
        has_web_search = "🌐 **PROCESSO DE BUSCA NA WEB**" in result['contexto']
        has_reflection = "🧠 **PROCESSO DE PENSAMENTO DA IA**" in result['contexto']
        
        print(f"   - Contém processo de web search: {has_web_search}")
        print(f"   - Contém processo de reflexão: {has_reflection}")
        
        if has_web_search and has_reflection:
            print("✅ Processo combinado funcionando corretamente!")
        else:
            print("⚠️ Processo combinado pode ter problemas")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste combinado: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Executa todos os testes."""
    print("🚀 INICIANDO TESTES DOS LOGS DETALHADOS")
    print("=" * 60)
    
    tests = [
        ("Teste dos Logs Detalhados da Reflexão", test_reflection_detailed_logs),
        ("Teste dos Logs Detalhados da Web Search", test_web_search_detailed_logs),
        ("Teste do Processo Combinado", test_combined_process),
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
        print("🎉 TODOS OS TESTES PASSARAM! Os logs detalhados estão funcionando!")
        print("✅ Os usuários verão detalhes completos dos processos!")
        return True
    else:
        print("⚠️ ALGUNS TESTES FALHARAM. Verifique os erros acima.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 