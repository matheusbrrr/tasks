#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.external_api import sync_external_issues

def test_sync():
    """Testa a sincronização diretamente"""
    print("🔄 Testando sincronização de issues para user_id = 6...")
    
    try:
        result = sync_external_issues(user_id=6)
        print("✅ Resultado da sincronização:")
        print(f"   📄 Criadas: {result.get('created', 0)}")
        print(f"   🔄 Atualizadas: {result.get('updated', 0)}")
        print(f"   ❌ Erros: {result.get('errors', 0)}")
        
        if result.get('message'):
            print(f"   💬 Mensagem: {result['message']}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    test_sync()
