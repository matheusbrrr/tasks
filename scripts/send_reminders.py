import smtplib
import sys
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, date
from typing import List

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal
from app.crud import get_reminder_tasks
from app.models import Task
from app.config import settings

def create_email_content(tasks: List[Task]) -> str:
    """Create HTML email content with tasks"""
    
    today_tasks = [t for t in tasks if t.due_date and t.due_date.date() == date.today()]
    overdue_tasks = [t for t in tasks if t.due_date and t.due_date.date() < date.today()]
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #3B82F6; color: white; padding: 20px; text-align: center; }}
            .summary {{ background-color: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 5px; }}
            .task {{ border-left: 4px solid #3B82F6; padding: 10px; margin: 10px 0; background-color: #fff; }}
            .task-overdue {{ border-left-color: #EF4444; }}
            .task-today {{ border-left-color: #F59E0B; }}
            .priority-high {{ color: #EF4444; font-weight: bold; }}
            .priority-medium {{ color: #F59E0B; font-weight: bold; }}
            .priority-low {{ color: #6B7280; }}
            .footer {{ text-align: center; margin-top: 30px; color: #6B7280; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📋 Lembrete de Tarefas</h1>
                <p>{datetime.now().strftime('%d/%m/%Y')}</p>
            </div>
            
            <div class="summary">
                <h3>📊 Resumo</h3>
                <p><strong>{len(today_tasks)}</strong> tarefas para hoje</p>
                <p><strong>{len(overdue_tasks)}</strong> tarefas atrasadas</p>
                <p><strong>{len(tasks)}</strong> tarefas pendentes no total</p>
            </div>
    """
    
    if today_tasks:
        html_content += """
            <h3>🎯 Tarefas para Hoje</h3>
        """
        for task in today_tasks:
            priority_class = f"priority-{task.priority}"
            html_content += f"""
            <div class="task task-today">
                <h4>{task.title} <span class="{priority_class}">({task.priority.upper()})</span></h4>
                <p>{task.description or 'Sem descrição'}</p>
                <small>Vencimento: {task.due_date.strftime('%d/%m/%Y %H:%M')}</small>
                {f'<br><small>Tags: {task.tags}</small>' if task.tags else ''}
            </div>
            """
    
    if overdue_tasks:
        html_content += """
            <h3>⚠️ Tarefas Atrasadas</h3>
        """
        for task in overdue_tasks:
            priority_class = f"priority-{task.priority}"
            days_overdue = (date.today() - task.due_date.date()).days
            html_content += f"""
            <div class="task task-overdue">
                <h4>{task.title} <span class="{priority_class}">({task.priority.upper()})</span></h4>
                <p>{task.description or 'Sem descrição'}</p>
                <small>Vencimento: {task.due_date.strftime('%d/%m/%Y %H:%M')} ({days_overdue} dias atrasado)</small>
                {f'<br><small>Tags: {task.tags}</small>' if task.tags else ''}
            </div>
            """
    
    if not today_tasks and not overdue_tasks:
        html_content += """
            <div class="summary">
                <h3>🎉 Parabéns!</h3>
                <p>Não há tarefas pendentes para hoje ou atrasadas!</p>
            </div>
        """
    
    html_content += """
            <div class="footer">
                <p>Este é um lembrete automático do Sistema de Tarefas</p>
                <p>Para visualizar todas as tarefas, acesse o sistema</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_content

def send_reminder_email(tasks: List[Task]) -> bool:
    """Send reminder email with tasks"""
    
    if not settings.SMTP_USERNAME or not settings.REMINDER_EMAIL:
        print("❌ Configurações de email não encontradas")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"📋 Lembrete de Tarefas - {datetime.now().strftime('%d/%m/%Y')}"
        msg['From'] = settings.SMTP_USERNAME
        msg['To'] = settings.REMINDER_EMAIL
        
        # Create HTML content
        html_content = create_email_content(tasks)
        html_part = MIMEText(html_content, 'html', 'utf-8')
        msg.attach(html_part)
        
        # Send email
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
        
        print("✅ Email de lembrete enviado com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao enviar email: {e}")
        return False

def main():
    """Main function to send reminders"""
    print(f"🚀 Iniciando envio de lembretes - {datetime.now()}")
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Get reminder tasks
        tasks = get_reminder_tasks(db)
        
        if not tasks:
            print("ℹ️ Nenhuma tarefa pendente encontrada")
            return
        
        print(f"📋 Encontradas {len(tasks)} tarefas pendentes")
        
        # Send email
        success = send_reminder_email(tasks)
        
        if success:
            print("✅ Processo de lembrete concluído com sucesso")
        else:
            print("❌ Falha no envio do email")
            
    except Exception as e:
        print(f"❌ Erro no processo: {e}")
        
    finally:
        db.close()

if __name__ == "__main__":
    main()
