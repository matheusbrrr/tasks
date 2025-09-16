#!/usr/bin/env python3
import requests
import json

def test_sync_external_issues():
    """Testa a sincronização de issues da API externa"""
    
    # URL do endpoint
    url = "http://localhost:8000/api/sync-external-issues/6"
    
    try:
        print("🔄 Iniciando sincronização de issues para user_id = 6...")
        
        # Fazer a requisição POST
        response = requests.post(url)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Sincronização realizada com sucesso!")
            print(f"📋 Resultado: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"❌ Erro na sincronização: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Erro: Não foi possível conectar ao servidor. Verifique se está rodando.")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

if __name__ == "__main__":
    test_sync_external_issues()
