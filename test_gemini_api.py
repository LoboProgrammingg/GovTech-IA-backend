#!/usr/bin/env python3
"""
Script para testar a API key do Gemini.
"""

import os
import requests
import json

def test_gemini_api():
    """Testa a API key do Gemini."""
    api_key = "AIzaSyDNIg28X9qKFh17Ipzyd7Kemv1Lu9wIHwc"
    
    print(f"🔍 Testando API key: {api_key[:20]}...")
    
    # Teste de embedding
    embedding_url = "https://generativelanguage.googleapis.com/v1beta/models/embedding-001:embedContent"
    
    headers = {
        "Content-Type": "application/json",
    }
    
    data = {
        "model": "models/embedding-001",
        "content": {
            "parts": [
                {
                    "text": "Hello, this is a test."
                }
            ]
        }
    }
    
    try:
        response = requests.post(
            f"{embedding_url}?key={api_key}",
            headers=headers,
            json=data,
            timeout=30
        )
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ API key válida! Embedding funcionando.")
            result = response.json()
            embedding_length = len(result.get("embedding", {}).get("values", []))
            print(f"📏 Embedding gerado com {embedding_length} dimensões")
        elif response.status_code == 429:
            print("⚠️ Quota excedida (429) - Muitas requisições por minuto")
            print("💡 Aguarde alguns minutos e tente novamente")
        elif response.status_code == 403:
            print("❌ API key inválida ou sem permissões (403)")
        else:
            print(f"❌ Erro: {response.status_code}")
            print(f"📄 Resposta: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Erro ao testar API: {e}")

if __name__ == "__main__":
    print("🚀 Teste da API Gemini")
    print("=" * 50)
    test_gemini_api()
    print("=" * 50)
    print("✅ Teste concluído")
