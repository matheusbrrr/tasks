#!/usr/bin/env python3
"""
Script para testar autenticação na API externa
"""

import os
import requests
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

def test_login():
    """Testa o login na API"""
    base_url = "https://api.intranet-dev.it4d.com.br/api/v1"
    
    # Solicitar credenciais se não estiverem no .env
    username = os.getenv("EXTERNAL_API_USERNAME")
    password = os.getenv("EXTERNAL_API_PASSWORD")
    
    if not username or username == "seu_usuario_aqui":
        username = input("Digite seu usuário/email: ")
    
    if not password or password == "sua_senha_aqui":
        password = input("Digite sua senha: ")
    
    print(f"🔑 Testando login com usuário: {username}")
    
    # Dados do login
    login_data = {
        "email": username,
        "password": password
    }
    
    try:
        # Tentar fazer login
        login_url = f"{base_url}/login"
        print(f"📡 Fazendo login em: {login_url}")
        
        response = requests.post(login_url, json=login_data, timeout=30)
        
        print(f"📊 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Login bem-sucedido!")
            
            # Procurar o token na resposta
            token = data.get("access_token") or data.get("token") or data.get("data", {}).get("token")
            
            if token:
                print(f"🎟️  Token obtido: {token[:50]}...")
                
                # Testar o token fazendo uma requisição
                print("🧪 Testando token...")
                test_url = f"{base_url}/issues?user_id=6&page=0"
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                test_response = requests.get(test_url, headers=headers, timeout=30)
                
                if test_response.status_code == 200:
                    test_data = test_response.json()
                    total_issues = test_data.get("count", 0)
                    total_pages = test_data.get("pages", 0)
                    print(f"🎉 Token funcionando! Encontradas {total_issues} issues em {total_pages} páginas")
                    
                    # Sugerir atualizar o .env
                    print(f"\n📝 Para atualizar o .env automaticamente:")
                    print(f"EXTERNAL_API_USERNAME={username}")
                    print(f"EXTERNAL_API_PASSWORD={password}")
                    print(f"EXTERNAL_API_TOKEN={token}")
                    
                else:
                    print(f"❌ Token não funciona: {test_response.status_code}")
                    print(f"Resposta: {test_response.text[:200]}")
            else:
                print("❌ Token não encontrado na resposta")
                print(f"Resposta completa: {data}")
        else:
            print("❌ Falha no login")
            print(f"Resposta: {response.text}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    test_login()
