from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from app.api import router as api_router
from app.database import engine, Base
from app.config import settings
from app.scheduler import init_scheduler
from app.external_api import sync_external_issues, sync_external_issues_fast, sync_external_issues_smart

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Management System",
    description="Sistema de gerenciamento de tarefas com interface Kanban",
    version="1.0.0"
)

# Initialize reminder scheduler
init_scheduler()

# Include API routes
app.include_router(api_router, prefix="/api")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def get_kanban(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/sync-external-issues/")
async def sync_external_issues_endpoint():
    """Endpoint para sincronização normal de issues externas"""
    try:
        result = sync_external_issues(6)
        
        # Mensagem personalizada baseada no resultado
        if result["errors"] > 0:
            message = f"⚠️ Sincronização concluída com {result['errors']} erro(s)"
        elif result["created"] > 0 or result["updated"] > 0:
            message = f"✅ Sincronização bem-sucedida"
        else:
            message = "ℹ️ Nenhuma alteração necessária"
            
        return {
            "message": message,
            "details": f"📊 Criadas: {result['created']}, Atualizadas: {result['updated']}, Erros: {result['errors']}",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na sincronização: {str(e)}")

@app.post("/api/sync-external-issues-fast/")
async def sync_external_issues_fast_endpoint():
    """Endpoint para sincronização rápida de issues externas (otimizado para múltiplas páginas)"""
    try:
        result = sync_external_issues_fast(6)
        
        # Mensagem personalizada baseada no resultado
        if result["errors"] > 0:
            message = f"⚠️ Sincronização concluída com {result['errors']} erro(s)"
        elif result["created"] > 0 or result["updated"] > 0:
            message = f"✅ Sincronização rápida bem-sucedida"
        else:
            message = "ℹ️ Nenhuma alteração necessária"
            
        return {
            "message": message,
            "details": f"📊 Criadas: {result['created']}, Atualizadas: {result['updated']}, Erros: {result['errors']}",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na sincronização rápida: {str(e)}")

@app.post("/api/sync-external-issues-smart/")
async def sync_external_issues_smart_endpoint():
    """Endpoint para sincronização inteligente que escolhe automaticamente o melhor método"""
    try:
        result = sync_external_issues_smart(6)
        
        # Mensagem personalizada baseada no resultado
        if result["errors"] > 0:
            message = f"⚠️ Sincronização concluída com {result['errors']} erro(s)"
        elif result["created"] > 0 or result["updated"] > 0:
            message = f"🧠 Sincronização inteligente bem-sucedida"
        else:
            message = "ℹ️ Nenhuma alteração necessária"
            
        return {
            "message": message,
            "details": f"📊 Criadas: {result['created']}, Atualizadas: {result['updated']}, Erros: {result['errors']}",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na sincronização inteligente: {str(e)}")

@app.get("/api/info")
def read_root():
    return {
        "message": "Sistema de Tarefas IT4D", 
        "status": "running", 
        "endpoints": {
            "sync_normal": "/api/sync-external-issues/",
            "sync_fast": "/api/sync-external-issues-fast/", 
            "sync_smart": "/api/sync-external-issues-smart/"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
