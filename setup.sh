#!/bin/bash

echo "🚀 Configurando Sistema de Tarefas..."

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Instale o Python 3.8+ primeiro."
    exit 1
fi

# Verificar se PostgreSQL está instalado
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL não encontrado. Instale o PostgreSQL primeiro."
    echo "Ubuntu/Debian: sudo apt install postgresql postgresql-contrib"
    echo "CentOS/RHEL: sudo yum install postgresql-server postgresql-contrib"
    exit 1
fi

# Criar ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar ambiente virtual
echo "🔄 Ativando ambiente virtual..."
source venv/bin/activate

# Instalar dependências
echo "📥 Instalando dependências..."
pip install -r requirements.txt

# Verificar se .env existe
if [ ! -f ".env" ]; then
    echo "⚙️ Criando arquivo de configuração..."
    cp .env.example .env
    echo "📝 IMPORTANTE: Edite o arquivo .env com suas configurações!"
    echo "   - Configure DATABASE_URL com suas credenciais do PostgreSQL"
    echo "   - Configure as credenciais de email SMTP"
    echo ""
    echo "Exemplo de edição:"
    echo "   nano .env"
    echo ""
    read -p "Pressione Enter para continuar após configurar o .env..."
fi

# Verificar conexão com banco
echo "🔌 Testando conexão com banco de dados..."
python3 -c "
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
load_dotenv()
try:
    engine = create_engine(os.getenv('DATABASE_URL'))
    engine.connect()
    print('✅ Conexão com banco OK!')
except Exception as e:
    print(f'❌ Erro na conexão: {e}')
    print('💡 Verifique se o PostgreSQL está rodando e as credenciais estão corretas')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo "❌ Falha na conexão com banco. Configure o PostgreSQL e .env primeiro."
    exit 1
fi

echo ""
echo "✅ Configuração concluída!"
echo ""
echo "🚀 Para iniciar o sistema:"
echo "   source venv/bin/activate"
echo "   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "🌐 Acesse: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "💡 Dicas:"
echo "   - Teste o envio de email: POST /api/test-reminder"
echo "   - Lembretes automáticos às 8:00 da manhã"
echo "   - Confira logs no terminal para debug"
