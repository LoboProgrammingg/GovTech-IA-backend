#!/usr/bin/env python3
"""
Script de teste para a tool de reflexão.
"""

import os
import sys
from dotenv import load_dotenv

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Carrega as variáveis de ambiente
load_dotenv()

def test_reflection_tool():
    """Testa a tool de reflexão."""
    try:
        from src.ai.tools.reflection import (
            create_reflection_tool,
            should_use_reflection,
            enhance_response_with_reflection
        )
        from src.ai.tools.config import ReflectionConfig
        
        print("🧪 TESTE DA TOOL DE REFLEXÃO")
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
        
        print("\n5️⃣ Testando criação da tool...")
        tool = create_reflection_tool()
        print(f"✅ Tool criada: {type(tool)}")
        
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
        
        print("\n7️⃣ Testando enhance_response_with_reflection...")
        original_response = "A gestão de riscos é importante para a organização."
        enhanced_response = enhance_response_with_reflection(
            original_question=test_question,
            original_response=original_response,
            context=test_context,
            thinking_steps=3
        )
        
        print(f"✅ Resposta original: {original_response}")
        print(f"✅ Resposta melhorada: {enhanced_response[:200]}...")
        
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_reflection_integration():
    """Testa a integração da reflexão no pipeline."""
    try:
        from src.ai.pipeline.handler import create_pipeline_with_separated_vectorstores
        
        print("\n🧪 TESTE DE INTEGRAÇÃO DA REFLEXÃO")
        print("=" * 50)
        
        print("\n1️⃣ Testando pipeline SEM reflexão...")
        pipeline_no_reflection = create_pipeline_with_separated_vectorstores(
            use_web_search=False,
            use_reflection=False
        )
        print("✅ Pipeline sem reflexão criado com sucesso")
        
        print("\n2️⃣ Testando pipeline COM reflexão...")
        pipeline_with_reflection = create_pipeline_with_separated_vectorstores(
            use_web_search=False,
            use_reflection=True
        )
        print("✅ Pipeline com reflexão criado com sucesso")
        
        print("\n3️⃣ Testando pipeline COM web search E reflexão...")
        pipeline_both = create_pipeline_with_separated_vectorstores(
            use_web_search=True,
            use_reflection=True
        )
        print("✅ Pipeline com ambas as tools criado com sucesso")
        
        print("\n🎉 TODOS OS TESTES DE INTEGRAÇÃO PASSARAM!")
        return True
        
    except Exception as e:
        print(f"❌ Erro durante o teste de integração: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Iniciando testes da tool de reflexão...")
    
    tool_success = test_reflection_tool()
    
    integration_success = test_reflection_integration()
    
    if tool_success and integration_success:
        print("\n🎉 TODOS OS TESTES PASSARAM COM SUCESSO!")
        print("✅ A tool de reflexão está funcionando corretamente!")
        sys.exit(0)
    else:
        print("\n❌ ALGUNS TESTES FALHARAM!")
        print("❌ Verifique os erros acima.")
        sys.exit(1)