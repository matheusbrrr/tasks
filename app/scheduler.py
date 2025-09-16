from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import atexit
import subprocess
import os
from app.config import settings

class ReminderScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        
        # Schedule daily reminders at 8:00 AM
        self.scheduler.add_job(
            func=self.send_reminders,
            trigger=CronTrigger(hour=8, minute=0),
            id='daily_reminders',
            name='Send daily task reminders',
            replace_existing=True
        )
        
        print("📅 Agendador de lembretes iniciado - Emails serão enviados diariamente às 8:00")
        
        # Shutdown scheduler when app exits
        atexit.register(lambda: self.scheduler.shutdown())
    
    def send_reminders(self):
        """Execute the reminder script"""
        try:
            script_path = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'send_reminders.py')
            result = subprocess.run(['python', script_path], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Lembrete enviado com sucesso")
            else:
                print(f"❌ Erro ao enviar lembrete: {result.stderr}")
                
        except Exception as e:
            print(f"❌ Erro no agendador: {e}")
    
    def send_test_reminder(self):
        """Send a test reminder immediately"""
        print("🧪 Enviando lembrete de teste...")
        self.send_reminders()

# Global scheduler instance
reminder_scheduler = None

def init_scheduler():
    """Initialize the reminder scheduler"""
    global reminder_scheduler
    if settings.ENVIRONMENT != "test":  # Don't start in test environment
        reminder_scheduler = ReminderScheduler()
    return reminder_scheduler
