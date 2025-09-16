#!/bin/bash

echo "🧪 DEMO - Sistema de Tarefas"
echo "============================="
echo ""

# Verificar se a aplicação está rodando
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Aplicação não está rodando em http://localhost:8000"
    echo "💡 Execute primeiro: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
    exit 1
fi

echo "✅ Aplicação rodando!"
echo ""

echo "📝 Criando tarefas de exemplo..."

# Criar algumas tarefas de exemplo
curl -s -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Finalizar relatório mensal",
    "description": "Compilar dados de vendas e criar apresentação para diretoria",
    "priority": "high",
    "due_date": "2025-09-17T17:00:00",
    "tags": "trabalho, relatório, vendas",
    "estimated_minutes": 120
  }' > /dev/null

curl -s -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Reunião com equipe de desenvolvimento",
    "description": "Revisar sprint atual e planejar próximas funcionalidades",
    "priority": "medium",
    "status": "doing",
    "due_date": "2025-09-16T14:00:00",
    "tags": "reunião, desenvolvimento, sprint",
    "estimated_minutes": 60
  }' > /dev/null

curl -s -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Responder emails pendentes",
    "description": "Verificar caixa de entrada e responder emails importantes",
    "priority": "low",
    "due_date": "2025-09-16T11:30:00",
    "tags": "email, comunicação",
    "estimated_minutes": 30
  }' > /dev/null

curl -s -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Implementar nova funcionalidade",
    "description": "Desenvolver sistema de notificações push para usuários",
    "priority": "high",
    "due_date": "2025-09-20T18:00:00",
    "tags": "desenvolvimento, funcionalidade, notificações",
    "estimated_minutes": 480
  }' > /dev/null

curl -s -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Backup do servidor",
    "description": "Verificar backups automáticos e fazer backup manual dos dados críticos",
    "priority": "medium",
    "status": "done",
    "due_date": "2025-09-15T20:00:00",
    "tags": "backup, servidor, manutenção",
    "estimated_minutes": 45
  }' > /dev/null

echo "✅ Tarefas criadas!"
echo ""

echo "📊 Status das tarefas:"
TASK_COUNT=$(curl -s http://localhost:8000/api/tasks | jq length)
TODO_COUNT=$(curl -s "http://localhost:8000/api/tasks?status=todo" | jq length)
DOING_COUNT=$(curl -s "http://localhost:8000/api/tasks?status=doing" | jq length)  
DONE_COUNT=$(curl -s "http://localhost:8000/api/tasks?status=done" | jq length)

echo "  📋 Total de tarefas: $TASK_COUNT"
echo "  🔘 A fazer: $TODO_COUNT"
echo "  🔄 Em progresso: $DOING_COUNT"
echo "  ✅ Concluídas: $DONE_COUNT"
echo ""

echo "🧪 Testando lembrete por email..."
curl -s -X POST http://localhost:8000/api/test-reminder > /dev/null
echo "✅ Teste de lembrete enviado! Verifique os logs da aplicação."
echo ""

echo "🌐 Acesse a interface web:"
echo "   http://localhost:8000"
echo ""
echo "📚 Documentação da API:"
echo "   http://localhost:8000/docs"
echo ""
echo "🎯 Funcionalidades para testar:"
echo "   • Interface Kanban com drag & drop visual"
echo "   • Filtros por status, prioridade e data"
echo "   • Busca por texto nas tarefas"
echo "   • Criar, editar e excluir tarefas"
echo "   • Mover tarefas entre colunas"
echo "   • Sistema de lembretes por email"
echo ""
echo "✨ Demo concluída! Divirta-se explorando o sistema!"
