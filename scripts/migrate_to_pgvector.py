#!/usr/bin/env python3
"""
Script para migrar de FAISS para PGVector.
Este script irá:
1. Limpar todas as coleções existentes no PostgreSQL
2. Reprocessar todos os documentos
3. Criar novas coleções no PGVector
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.vectorstore.ingestion import process_and_ingest_documents


def main():
    """Função principal para executar a migração."""
    print("🚀 INICIANDO MIGRAÇÃO DE FAISS PARA PGVECTOR")
    print("=" * 50)
    
    try:
        # Executar o processo de ingestão
        result = process_and_ingest_documents()
        
        if result["status"] == "success":
            print("\n✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
            print(f"📊 {result['message']}")
        else:
            print("\n❌ ERRO NA MIGRAÇÃO!")
            print(f"📊 {result['message']}")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ ERRO CRÍTICO DURANTE A MIGRAÇÃO: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 