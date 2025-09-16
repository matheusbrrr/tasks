# 🚀 INÍCIO RÁPIDO - Sistema de Tarefas

## ⚡ Configuração Expressa (5 minutos)

### 1. Configurar PostgreSQL
```bash
# Instalar PostgreSQL (se não tiver)
sudo apt install postgresql postgresql-contrib  # Ubuntu/Debian

# Criar banco e usuário
sudo -u postgres psql -f setup_database.sql
```

### 2. Configurar Aplicação
```bash
# Executar script de setup automático
./setup.sh

# OU manual:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env com suas configurações
```

### 3. Iniciar Sistema
```bash
# Ativar ambiente virtual
source venv/bin/activate

# Executar aplicação
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Testar
```bash
# Em outro terminal, executar demo
./demo.sh

# Acessar interface
http://localhost:8000
```

---

## 🎯 Links Importantes

- **Interface Web**: http://localhost:8000
- **API Documentação**: http://localhost:8000/docs  
- **API Redoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Teste Email**: POST http://localhost:8000/api/test-reminder

---

## 📧 Configuração de Email

### Gmail:
1. Ative verificação em 2 etapas
2. Gere senha de app: https://myaccount.google.com/apppasswords
3. Use a senha gerada no `.env`

### Outros provedores:
- **Outlook**: smtp-mail.outlook.com:587
- **Yahoo**: smtp.mail.yahoo.com:587
- **Custom SMTP**: Configure no .env

---

## 🆘 Problemas Comuns

### Banco não conecta:
```bash
# Verificar se PostgreSQL está rodando
sudo systemctl status postgresql

# Testar conexão
psql -h localhost -U tasks_user -d tasks_db
```

### Email não envia:
```bash
# Verificar configurações no .env
# Para Gmail, usar senha de app
# Testar: curl -X POST http://localhost:8000/api/test-reminder
```

### Aplicação não inicia:
```bash
# Verificar dependências
pip install -r requirements.txt

# Verificar Python
python --version  # Precisa ser 3.8+

# Verificar logs
python -m uvicorn app.main:app --log-level debug
```

---

## 🎨 Personalização

### Mudar horário dos lembretes:
Edite `app/scheduler.py` linha 13:
```python
CronTrigger(hour=9, minute=0)  # 9:00 da manhã
```

### Adicionar campos:
1. Modifique `app/models.py`
2. Atualize `app/schemas.py`  
3. Edite interface em `templates/index.html`

---

**✨ Pronto! Seu sistema de tarefas está funcionando!**

Para suporte, verifique o `README.md` completo.
