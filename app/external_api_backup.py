import os
import requests
import logging
import asyncio
import aiohttp
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import SessionLocal
from app import models, crud
from app.schemas import TaskCreate
import concurrent.futures
from threading import Lock

# Configurar logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class ExternalAPIIntegration:
    def __init__(self, db: Session = None):
        base_api_url = os.getenv("EXTERNAL_API_BASE_URL", "https://api.intranet-dev.it4d.com.br/api/v1")
        self.base_url = f"{base_api_url}/issues"
        self.api_base = base_api_url
        self.token = os.getenv("EXTERNAL_API_TOKEN", "")
        self.username = os.getenv("EXTERNAL_API_USERNAME", "")
        self.password = os.getenv("EXTERNAL_API_PASSWORD", "")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        self.db = db
        self._lock = Lock()  # Para thread safety
    
    def login(self) -> bool:
        """Faz login na API e obtém um novo token"""
        if not self.username or not self.password:
            logger.error("Credenciais de login não configuradas")
            return False
            
        login_url = f"{self.api_base}/login"
        login_data = {
            "email": self.username,  # Assumindo que usa email
            "password": self.password
        }
        
        try:
            logger.info(f"Fazendo login na API: {login_url}")
            response = requests.post(login_url, json=login_data, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            new_token = data.get("access_token") or data.get("token")
            
            if new_token:
                self.token = new_token
                self.headers["Authorization"] = f"Bearer {self.token}"
                logger.info("Login realizado com sucesso, token atualizado")
                return True
            else:
                logger.error(f"Token não encontrado na resposta: {data}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro no login: {e}")
            return False
    
    def _map_status(self, external_status) -> str:
        """Mapeia status da API externa para status interno"""
        if not external_status:
            return "todo"
            
        # Converter para string se for número ou outro tipo
        status_str = str(external_status).lower()
        
        status_map = {
            "open": "todo",
            "in_progress": "doing", 
            "doing": "doing",
            "closed": "done",
            "done": "done",
            "completed": "done"
        }
        return status_map.get(status_str, "todo")
    
    def _map_priority(self, external_priority) -> str:
        """Mapeia prioridade da API externa para prioridade interna"""
        if external_priority is None:
            return "medium"
            
        # Se for número, mapear de acordo
        if isinstance(external_priority, (int, float)):
            if external_priority == 0:
                return "low"
            elif external_priority == 1:
                return "medium"
            elif external_priority >= 2:
                return "high"
            else:
                return "medium"
        
        # Se for string, mapear normalmente
        priority_str = str(external_priority).lower()
        priority_map = {
            "low": "low",
            "medium": "medium", 
            "high": "high",
            "urgent": "high",
            "critical": "high"
        }
        return priority_map.get(priority_str, "medium")
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Converte string de data para datetime"""
        if not date_str:
            return None
        
        try:
            # Tenta diferentes formatos de data
            formats = [
                "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%dT%H:%M:%S.%fZ", 
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d"
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
                    
            logger.warning(f"Não foi possível converter a data: {date_str}")
            return None
            
        except Exception as e:
            logger.error(f"Erro ao converter data {date_str}: {e}")
            return None
    
    def fetch_issues_by_user(self, user_id: int) -> List[Dict]:
        """Busca todas as issues de um usuário específico com paginação"""
        all_issues = []
        page = 1  # A API usa página começando em 1
        
        while True:
            # Usar a estrutura de URL simplificada que funciona
            url = f"{self.base_url}/?user_id={user_id}&limit=15&page={page}"
            logger.info(f"Buscando issues do usuário {user_id} - Página {page}")
            logger.debug(f"URL: {url}")
            
            try:
                response = requests.get(url, headers=self.headers, timeout=30)
                
                # Se receber 401, tentar fazer login e repetir
                if response.status_code == 401:
                    logger.warning("Token expirado, tentando fazer login...")
                    if self.login():
                        logger.info("Login realizado com sucesso, tentando novamente...")
                        self.headers["Authorization"] = f"Bearer {self.token}"
                        response = requests.get(url, headers=self.headers, timeout=30)
                    else:
                        logger.error("Falha no login, abortando...")
                        break
                
                response.raise_for_status()
                data = response.json()
                
                issues = data.get("data", [])
                if not issues:
                    logger.info(f"Nenhuma issue encontrada na página {page}")
                    break
                
                all_issues.extend(issues)
                logger.info(f"Página {page}: {len(issues)} issues encontradas")
                
                # Verificar se há mais páginas
                pagination = data.get("pagination", {})
                current_page = pagination.get("current_page", page)
                total_pages = pagination.get("last_page", page)
                
                if current_page >= total_pages:
                    logger.info(f"Última página atingida ({current_page}/{total_pages})")
                    break
                
                page += 1
                
            except Exception as e:
                logger.error(f"Erro ao buscar página {page}: {e}")
                break
        
        logger.info(f"Total de issues coletadas: {len(all_issues)}")
        return all_issues

    async def fetch_page_async(self, session, user_id: int, page: int) -> List[Dict]:
        """Busca uma página específica de forma assíncrona"""
        url = f"{self.base_url}/?user_id={user_id}&limit=15&page={page}"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        try:
            async with session.get(url, headers=headers, timeout=30) as response:
                if response.status == 401:
                    # Token expirado, fazer login (de forma síncrona)
                    with self._lock:
                        if self.login():
                            headers["Authorization"] = f"Bearer {self.token}"
                            # Tentar novamente com novo token
                            async with session.get(url, headers=headers, timeout=30) as retry_response:
                                retry_response.raise_for_status()
                                data = await retry_response.json()
                                return data.get("data", [])
                        else:
                            logger.error("Falha no login assíncrono")
                            return []
                
                response.raise_for_status()
                data = await response.json()
                return data.get("data", [])
                
        except Exception as e:
            logger.error(f"Erro ao buscar página {page} assíncronamente: {e}")
            return []

    async def fetch_all_pages_async(self, user_id: int) -> List[Dict]:
        """Busca todas as páginas de forma assíncrona e paralela"""
        # Primeiro, determinar quantas páginas existem
        first_page_url = f"{self.base_url}/?user_id={user_id}&limit=15&page=1"
        
        try:
            response = requests.get(first_page_url, headers=self.headers, timeout=30)
            if response.status_code == 401:
                if self.login():
                    self.headers["Authorization"] = f"Bearer {self.token}"
                    response = requests.get(first_page_url, headers=self.headers, timeout=30)
                else:
                    logger.error("Falha no login inicial")
                    return []
            
            response.raise_for_status()
            data = response.json()
            pagination = data.get("pagination", {})
            total_pages = pagination.get("last_page", 1)
            
            logger.info(f"Total de páginas a buscar: {total_pages}")
            
            # Buscar todas as páginas em paralelo
            async with aiohttp.ClientSession() as session:
                tasks = []
                for page in range(1, total_pages + 1):
                    task = self.fetch_page_async(session, user_id, page)
                    tasks.append(task)
                
                # Executar todas as tarefas em paralelo
                logger.info("Iniciando busca paralela de todas as páginas...")
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Consolidar resultados
                all_issues = []
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        logger.error(f"Erro na página {i+1}: {result}")
                        continue
                    if isinstance(result, list):
                        all_issues.extend(result)
                        logger.info(f"Página {i+1}: {len(result)} issues coletadas")
                
                logger.info(f"Total de issues coletadas assincronamente: {len(all_issues)}")
                return all_issues
                
        except Exception as e:
            logger.error(f"Erro na busca assíncrona: {e}")
            return []

    def fetch_issues_by_user_fast(self, user_id: int) -> List[Dict]:
        """Versão rápida que usa busca assíncrona"""
        try:
            # Executar busca assíncrona
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(self.fetch_all_pages_async(user_id))
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Erro na busca rápida, usando método síncrono: {e}")
            return self.fetch_issues_by_user(user_id)
                    if self.login():
                        logger.info("Login bem-sucedido, repetindo requisição...")
                        response = requests.get(url, headers=self.headers, timeout=30)
                    else:
                        logger.error("Falha no login, abortando sincronização")
                        break
                
                response.raise_for_status()
                data = response.json()
                
                logger.debug(f"Resposta da API - Página {page}: count={data.get('count', 0)}, pages={data.get('pages', 0)}")
                
                # Extrair issues dos dados
                issues = data.get('data', [])
                
                if not issues:
                    logger.info(f"Nenhuma issue encontrada na página {page}, finalizando busca")
                    break
                    
                all_issues.extend(issues)
                
                # Verificar informações de paginação
                current_page = data.get('page', page)
                total_pages = data.get('pages', 1)
                total_count = data.get('count', 0)
                
                logger.info(f"Página {page}/{total_pages} processada - {len(issues)} issues encontradas (total acumulado: {len(all_issues)}/{total_count})")
                
                # Se chegou na última página
                if current_page >= total_pages:
                    logger.info("Última página atingida")
                    break
                    
                page += 1
                
                # Limite de segurança para evitar loop infinito
                if page > 50:  # 50 páginas * 15 = 750 issues max
                    logger.warning("Limite de 50 páginas atingido, parando busca")
                    break
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Erro ao buscar issues da página {page}: {e}")
                break
        
        logger.info(f"Total de {len(all_issues)} issues encontradas para o usuário {user_id}")
        return all_issues
    
    def bulk_process_issues(self, issues: List[Dict], user_id: int, db: Session) -> Dict[str, int]:
        """Processa issues em lotes para melhor performance"""
        result = {"created": 0, "updated": 0, "errors": 0}
        
        if not issues:
            return result
            
        batch_size = 50  # Processar em lotes de 50
        total_batches = (len(issues) + batch_size - 1) // batch_size
        
        logger.info(f"Processando {len(issues)} issues em {total_batches} lotes de {batch_size}")
        
        # Primeiro, buscar todos os external_ids existentes de uma vez
        external_ids = [str(issue.get("id")) for issue in issues if issue.get("id")]
        existing_tasks = {}
        
        if external_ids:
            # Query única para buscar todas as tarefas existentes
            existing_records = db.query(models.Task).filter(
                models.Task.external_id.in_(external_ids)
            ).all()
            existing_tasks = {task.external_id: task for task in existing_records}
            logger.info(f"Encontradas {len(existing_tasks)} tarefas existentes no banco")
        
        # Processar em lotes
        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min(start_idx + batch_size, len(issues))
            batch = issues[start_idx:end_idx]
            
            logger.info(f"Processando lote {batch_num + 1}/{total_batches} ({len(batch)} issues)")
            
            batch_result = self._process_batch(batch, user_id, db, existing_tasks)
            
            # Somar resultados
            result["created"] += batch_result["created"]
            result["updated"] += batch_result["updated"] 
            result["errors"] += batch_result["errors"]
            
            # Commit a cada lote para evitar transações muito grandes
            try:
                db.commit()
                logger.debug(f"Lote {batch_num + 1} commitado com sucesso")
            except Exception as e:
                db.rollback()
                logger.error(f"Erro ao commitar lote {batch_num + 1}: {e}")
                result["errors"] += len(batch)
                
        return result
    
    def _process_batch(self, batch: List[Dict], user_id: int, db: Session, existing_tasks: Dict) -> Dict[str, int]:
        """Processa um lote específico de issues"""
        result = {"created": 0, "updated": 0, "errors": 0}
        
        new_tasks = []
        
        for issue in batch:
            try:
                external_id = str(issue.get("id"))
                
                # Preparar dados da tarefa
                task_data = {
                    "title": issue.get("summary", f"Issue #{external_id}"),
                    "description": issue.get("description", ""),
                    "status": self._map_status(issue.get("status", "open")),
                    "priority": self._map_priority(issue.get("priority", "medium")),
                    "due_date": self._parse_date(issue.get("due_date")),
                    "external_id": external_id,
                    "tags": f"api_externa,user_{user_id}"
                }
                
                if external_id in existing_tasks:
                    # Atualizar tarefa existente
                    existing_task = existing_tasks[external_id]
                    for key, value in task_data.items():
                        if key != "external_id":  # Não alterar external_id
                            setattr(existing_task, key, value)
                    result["updated"] += 1
                    
                else:
                    # Criar nova tarefa
                    new_task = models.Task(**task_data)
                    new_tasks.append(new_task)
                    result["created"] += 1
                    
            except Exception as e:
                result["errors"] += 1
                logger.error(f"Erro ao processar issue {issue.get('id', 'unknown')}: {e}")
                
        # Adicionar todas as novas tarefas de uma vez
        if new_tasks:
            try:
                db.add_all(new_tasks)
                logger.debug(f"Adicionadas {len(new_tasks)} novas tarefas ao lote")
            except Exception as e:
                logger.error(f"Erro ao adicionar lote de tarefas: {e}")
                result["errors"] += len(new_tasks)
                result["created"] -= len(new_tasks)
                
        return result

    def sync_user_issues_fast(self, user_id: int) -> Dict[str, int]:
        """Versão otimizada da sincronização com busca paralela e processamento em lotes"""
        logger.info(f"🚀 INICIANDO SINCRONIZAÇÃO RÁPIDA PARA USUÁRIO {user_id}")
        start_time = datetime.now()
        
        result = {"created": 0, "updated": 0, "errors": 0}
        
        try:
            # Buscar issues da API externa usando método rápido
            logger.info("📡 Buscando issues da API externa (modo paralelo)...")
            external_issues = self.fetch_issues_by_user_fast(user_id)
            
            if not external_issues:
                logger.warning("❌ Nenhuma issue encontrada para sincronizar")
                return result
            
            logger.info(f"✅ Coletadas {len(external_issues)} issues em paralelo")
            
            # Usar a sessão passada no construtor ou criar uma nova
            db = self.db if self.db else SessionLocal()
            
            try:
                # Processar issues em lotes para melhor performance
                logger.info("⚡ Processando issues em lotes otimizados...")
                result = self.bulk_process_issues(external_issues, user_id, db)
                        
            finally:
                # Fechar sessão apenas se foi criada localmente
                if not self.db:
                    db.close()
                    
        except Exception as e:
            logger.error(f"❌ Erro geral na sincronização rápida: {e}")
            result["errors"] += 1
            
        # Calcular tempo decorrido
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info(f"🎯 Sincronização rápida concluída em {duration:.2f} segundos: {result}")
        return result
    
    def sync_user_issues(self, user_id: int = 6) -> Dict[str, int]:
        """Sincroniza issues do usuário com o banco local"""
        result = {"created": 0, "updated": 0, "errors": 0}
        
        try:
            # Buscar issues da API externa
            external_issues = self.fetch_issues_by_user(user_id)
            
            if not external_issues:
                logger.warning("Nenhuma issue encontrada para sincronizar")
                return result
            
            logger.info(f"Processando {len(external_issues)} issues...")
            
            # Usar a sessão passada no construtor ou criar uma nova
            db = self.db if self.db else SessionLocal()
            
            try:
                # Processar cada issue
                for i, issue in enumerate(external_issues):
                    try:
                        logger.info(f"Processando issue {i+1}/{len(external_issues)}: {issue.get('id')} - {issue.get('title', 'Sem título')}")
                        
                        # Verificar se já existe no banco
                        external_id = str(issue.get("id"))
                        existing_task = db.query(models.Task).filter(
                            models.Task.external_id == external_id
                        ).first()
                        
                        # Preparar dados da tarefa
                        task_data = {
                            "title": issue.get("summary", f"Issue #{external_id}"),
                            "description": issue.get("description", ""),
                            "status": self._map_status(issue.get("status", "open")),
                            "priority": self._map_priority(issue.get("priority", "medium")),
                            "due_date": self._parse_date(issue.get("due_date")),
                            "external_id": external_id,
                            "tags": f"api_externa,user_{user_id}"
                        }
                        
                        logger.debug(f"Dados da tarefa: {task_data}")
                        
                        if existing_task:
                            # Atualizar tarefa existente
                            for key, value in task_data.items():
                                if key != "external_id":  # Não alterar external_id
                                    setattr(existing_task, key, value)
                            
                            db.commit()
                            result["updated"] += 1
                            logger.info(f"Tarefa atualizada: {external_id}")
                            
                        else:
                            # Criar nova tarefa
                            new_task = models.Task(**task_data)
                            db.add(new_task)
                            db.commit()
                            result["created"] += 1
                            logger.info(f"Nova tarefa criada: {external_id}")
                            
                    except Exception as e:
                        result["errors"] += 1
                        logger.error(f"Erro ao processar issue {issue.get('id', 'unknown')}: {e}")
                        continue
                        
            finally:
                # Fechar sessão apenas se foi criada localmente
                if not self.db:
                    db.close()
                        
        except Exception as e:
            logger.error(f"Erro geral na sincronização: {e}")
            result["errors"] += 1
            
        logger.info(f"Sincronização concluída: {result}")
        return result

def sync_external_issues(user_id: int = 6) -> Dict[str, int]:
    """Função standalone para sincronizar issues"""
    with SessionLocal() as db:
        integration = ExternalAPIIntegration(db)
        return integration.sync_user_issues(user_id)

def sync_external_issues_fast(user_id: int = 6) -> Dict[str, int]:
    """Função standalone para sincronização rápida de issues"""
    with SessionLocal() as db:
        integration = ExternalAPIIntegration(db)
        return integration.sync_user_issues_fast(user_id)

if __name__ == "__main__":
    # Executar sincronização diretamente
    print("Iniciando sincronização de issues...")
    result = sync_external_issues(6)
    print(f"Resultado: {result}")
