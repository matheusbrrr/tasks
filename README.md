# Sistema de Tarefas - Kanban Responsivo

## 📋 Descrição

Sistema completo de gerenciamento de tarefas com interface Kanban responsiva, desenvolvido com FastAPI (Python) e PostgreSQL, seguindo os melhores padrões de desenvolvimento.

## ✨ Características

### 🎯 Funcionalidades Principais
- **Interface Kanban**: Visualização em colunas (A Fazer, Em Progresso, Concluído)
- **Drag & Drop**: Arraste e solte tarefas entre colunas
- **Responsivo**: Interface adaptável para desktop, tablet e mobile
- **Filtros Avançados**: Por status, categoria, prioridade, data e tarefas atrasadas
- **Gerenciamento Completo**: CRUD completo de tarefas
- **Notificações por Email**: Lembretes automáticos de tarefas

### 📱 Design Responsivo
- **Desktop**: Layout em 3 colunas com drag & drop
- **Mobile**: Interface em abas com navegação touch-friendly
- **Tablet**: Layout adaptável entre os dois modos

### 🛠 Tecnologias Utilizadas

#### Backend
- **FastAPI**: Framework web moderno e rápido
- **PostgreSQL**: Banco de dados relacional robusto
- **SQLAlchemy**: ORM para Python
- **Pydantic**: Validação de dados
- **APScheduler**: Agendamento de tarefas

#### Frontend
- **Tailwind CSS**: Framework CSS utility-first
- **Alpine.js**: Framework JavaScript reativo e leve
- **Font Awesome**: Ícones
- **HTML5 Drag & Drop API**: Funcionalidade nativa

## � Instalação e Configuração

### Pré-requisitos
- Python 3.8+
- PostgreSQL
- Git

### 1. Clone o repositório
```bash
git clone <seu-repositorio>
cd task-system
```

### 2. Crie e ative um ambiente virtual
```bash
python -m venv venv
source venv/bin/activate  # No Linux/Mac
# ou
venv\Scripts\activate     # No Windows
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure o banco de dados

#### Instalar PostgreSQL
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

#### Criar banco e usuário
```bash
sudo -u postgres psql
CREATE DATABASE task_management;
CREATE USER taskuser WITH PASSWORD 'taskpass123';
GRANT ALL PRIVILEGES ON DATABASE task_management TO taskuser;
ALTER USER taskuser CREATEDB;
\q
```

### 5. Configurar variáveis de ambiente
Crie um arquivo `.env` na raiz do projeto:
```env
DATABASE_URL=postgresql://taskuser:taskpass123@localhost/task_management
SECRET_KEY=seu_secret_key_aqui
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=seu_email@gmail.com
SMTP_PASSWORD=sua_senha_app
```

### 6. Executar o sistema
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

O sistema estará disponível em: `http://localhost:8000`

## 📖 Como Usar

### Interface Desktop
1. **Criar Tarefa**: Clique no botão "Nova Tarefa"
2. **Visualizar**: Use as 3 colunas do Kanban
3. **Mover Tarefas**: Arraste e solte entre colunas
4. **Filtrar**: Use os filtros no topo da página
5. **Editar**: Clique no ícone de edição na tarefa

### Interface Mobile
1. **Navegação**: Use as abas na parte superior
2. **Criar Tarefa**: Toque no botão "+"
3. **Visualizar**: Navegue entre as abas (A Fazer, Em Progresso, Concluído)
4. **Mover Tarefas**: Use os botões na tarefa ou arraste
5. **Filtros**: Toque no ícone de filtro

### Funcionalidades Avançadas
- **Tags**: Adicione tags separadas por vírgula
- **Tempo Estimado**: Defina tempo em minutos
- **Data de Vencimento**: Configure prazo com data e hora
- **Prioridades**: Baixa, Média ou Alta
- **Categorias**: Trabalho, Pessoal, Estudos ou Outros

## � Estrutura do Projeto

```
task-system/
├── app/
│   ├── __init__.py
│   ├── main.py          # Aplicação principal FastAPI
│   ├── models.py        # Modelos SQLAlchemy
│   ├── schemas.py       # Schemas Pydantic
│   ├── crud.py          # Operações CRUD
│   └── database.py      # Configuração do banco
├── templates/
│   └── index.html       # Interface principal responsiva
├── static/
│   └── app.js          # JavaScript do frontend
├── requirements.txt     # Dependências Python
├── setup_db.py         # Script de configuração do banco
└── README.md           # Este arquivo
```

## 🎨 Características do Design

### Cores e Tema
- **Primária**: Azul (#3b82f6)
- **Secundária**: Cinza
- **Background**: Cinza claro (#f9fafb)
- **Cards**: Branco com sombra sutil

### Responsividade
- **Breakpoints**: sm (640px), md (768px), lg (1024px)
- **Grid**: CSS Grid e Flexbox
- **Touch**: Otimizado para dispositivos touch

### Acessibilidade
- **Focus States**: Indicadores visuais claros
- **ARIA Labels**: Navegação acessível
- **Contraste**: Seguindo diretrizes WCAG

## 🔒 Segurança

- **Validação**: Pydantic para validação de dados
- **Sanitização**: Prevenção contra XSS
- **Headers**: Configurações de segurança
- **Environment**: Variáveis sensíveis em arquivo .env

## 📊 API Endpoints

### Tarefas
- `GET /api/tasks` - Listar tarefas com filtros
- `POST /api/tasks` - Criar nova tarefa
- `PUT /api/tasks/{id}` - Atualizar tarefa
- `DELETE /api/tasks/{id}` - Deletar tarefa
- `PATCH /api/tasks/{id}/status` - Atualizar status

### Documentação
- `GET /docs` - Swagger UI
- `GET /redoc` - ReDoc

## � Troubleshooting

### Problemas Comuns

1. **Erro de Conexão com Banco**
   - Verifique se o PostgreSQL está rodando
   - Confirme as credenciais no arquivo .env

2. **Porta em Uso**
   - Altere a porta: `--port 8001`
   - Ou mate o processo: `sudo lsof -t -i tcp:8000 | xargs kill -9`

3. **Problemas de Permissão**
   - Execute: `sudo chown -R $USER:$USER .`

## 🔄 Desenvolvimento

### Executar em Modo de Desenvolvimento
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Estrutura de Commits
- `feat:` Nova funcionalidade
- `fix:` Correção de bug
- `docs:` Documentação
- `style:` Formatação
- `refactor:` Refatoração de código

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📞 Suporte

Para dúvidas e suporte, entre em contato através de:
- Email: [seu_email@exemplo.com]
- Issues: [GitHub Issues]

---

**Desenvolvido com ❤️ usando as melhores práticas de desenvolvimento web**
