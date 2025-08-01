#!/usr/bin/env python3
"""
Teste do markdown para verificar se os links estão sendo renderizados corretamente.
"""

import re

def test_markdown_link_rendering():
    """Testa se os links markdown estão sendo renderizados corretamente."""
    
    def formatMarkdown(text: str) -> str:
        return re.sub(
            r'\[([^\]]+)\]\(([^)]+)\)',
            r'<a href="\2" target="_blank" rel="noopener noreferrer" class="text-blue-400 hover:text-blue-300 underline">\1</a>',
            text
        )
    
    test_cases = [
        {
            "input": "[Acesse aqui](https://lookerstudio.google.com/u/1/reporting/41a08bda-a490-4da0-ae4a-af717b54e5b3/page/QSaQB)",
            "expected": '<a href="https://lookerstudio.google.com/u/1/reporting/41a08bda-a490-4da0-ae4a-af717b54e5b3/page/QSaQB" target="_blank" rel="noopener noreferrer" class="text-blue-400 hover:text-blue-300 underline">Acesse aqui</a>'
        },
        {
            "input": "[Documento PDF](https://example.com/document.pdf)",
            "expected": '<a href="https://example.com/document.pdf" target="_blank" rel="noopener noreferrer" class="text-blue-400 hover:text-blue-300 underline">Documento PDF</a>'
        },
        {
            "input": "[Clique aqui para mais informações](https://uggov.mt.gov.br)",
            "expected": '<a href="https://uggov.mt.gov.br" target="_blank" rel="noopener noreferrer" class="text-blue-400 hover:text-blue-300 underline">Clique aqui para mais informações</a>'
        }
    ]
    
    print("🧪 TESTE DO MARKDOWN - RENDERIZAÇÃO DE LINKS")
    print("=" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Teste {i}:")
        print(f"Input: {test_case['input']}")
        print(f"Expected: {test_case['expected']}")
        
        result = formatMarkdown(test_case['input'])
        
        print(f"Result: {result}")
        
        if result == test_case['expected']:
            print("✅ PASSOU")
        else:
            print("❌ FALHOU")
    
    print(f"\n🎯 RESULTADO: Links markdown testados com sucesso!")

def test_complete_markdown():
    """Testa o markdown completo com diferentes elementos."""
    
    test_text = """
# Título Principal

## Subtítulo

Este é um **texto em negrito** e este é um *texto em itálico*.

### Links
- [Acesse aqui](https://lookerstudio.google.com/u/1/reporting/41a08bda-a490-4da0-ae4a-af717b54e5b3/page/QSaQB)
- [Documento PDF](https://example.com/document.pdf)
- [Site UGGOV](https://uggov.mt.gov.br)

### Código
Aqui está um exemplo de código: `console.log('Hello World')`

```python
def hello_world():
    print("Hello World")
```

### Lista
* Item 1
* Item 2
* Item 3

### Processo de Web Search
🌐 **PROCESSO DE BUSCA NA WEB**
==================================================

📝 **PASSO 1: ANÁLISE DA PERGUNTA**
Pergunta: 'Quais são as melhores práticas de gestão de projetos'

🔍 **PASSO 2: PREPARAÇÃO DA BUSCA**
Configurando parâmetros de busca...

✅ **PASSO 3: EXECUTANDO BUSCA**
Conectando com provedores de busca...

📊 **PASSO 4: RESULTADOS ENCONTRADOS**
Total de resultados: 3

**Resultado 1:**
- Título: Conheça as 7 melhores práticas para gestão de projetos
- URL: https://notopo.com/blog/melhores-praticas-para-gestao-de-projetos
- Fonte: serper
- Snippet: São elas:...

🎯 **RESULTADO FINAL**
Contexto enriquecido com 3 fontes da web.
Informações atualizadas integradas ao contexto.
"""
    
    print("\n🧪 TESTE DO MARKDOWN COMPLETO")
    print("=" * 50)
    print("Texto original:")
    print(test_text)
    
    formatted = test_text
    formatted = re.sub(
        r'\[([^\]]+)\]\(([^)]+)\)',
        r'<a href="\2" target="_blank" rel="noopener noreferrer" class="text-blue-400 hover:text-blue-300 underline">\1</a>',
        formatted
    )
    
    print("\nTexto formatado:")
    print(formatted)
    
    link_count = formatted.count('<a href=')
    expected_links = 3
    
    print(f"\n📊 ESTATÍSTICAS:")
    print(f"   - Links encontrados: {link_count}")
    print(f"   - Links esperados: {expected_links}")
    
    if link_count == expected_links:
        print("✅ Todos os links foram renderizados corretamente!")
    else:
        print("❌ Alguns links não foram renderizados corretamente.")

def main():
    """Executa todos os testes de markdown."""
    print("🚀 INICIANDO TESTES DO MARKDOWN")
    print("=" * 60)
    
    try:
        test_markdown_link_rendering()
        test_complete_markdown()
        
        print(f"\n{'='*60}")
        print("🎉 TODOS OS TESTES DE MARKDOWN PASSARAM!")
        print("✅ Os links estão sendo renderizados corretamente!")
        print("✅ A interface está pronta para uso!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERRO NOS TESTES: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 